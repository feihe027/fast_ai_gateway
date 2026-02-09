from fastapi import APIRouter, Depends, HTTPException, Header, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Annotated
import time
import uuid
import json

from app.database import get_db
from app.models import GatewayKey
from app.schemas import ChatCompletionRequest
from app.services.proxy import proxy_service
from app.services.logging import log_request
from app.services.security import security_service

router = APIRouter()

async def verify_api_key(
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
    db: AsyncSession = Depends(get_db)
) -> GatewayKey:
    # 1. IP Check
    client_ip = request.client.host
    if not security_service.check_ip(client_ip):
        raise HTTPException(status_code=403, detail="Access denied by IP rule")

    if not authorization:
        raise HTTPException(status_code=401, detail="Missing API Key")
    
    try:
        scheme, key = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

    result = await db.execute(select(GatewayKey).where(GatewayKey.key == key))
    gateway_key = result.scalar_one_or_none()
    
    if not gateway_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    
    if not gateway_key.is_active:
        raise HTTPException(status_code=403, detail="API Key is inactive")
        
    return gateway_key

@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    background_tasks: BackgroundTasks,
    gateway_key: GatewayKey = Depends(verify_api_key)
):
    # 2. Sensitive Word Check (Prompt)
    full_prompt = ""
    if isinstance(request.messages, list):
        for msg in request.messages:
            # msg is a Pydantic model (ChatMessage), not a dict
            if hasattr(msg, "content"):
                full_prompt += str(msg.content) + "\n"
            elif isinstance(msg, dict) and "content" in msg:
                full_prompt += str(msg["content"]) + "\n"
    else:
        full_prompt = str(request.messages)
        
    print(f"DEBUG: Checking prompt: {full_prompt}")
    if security_service.check_sensitive_content(full_prompt):
        print("DEBUG: Blocked by sensitive content")
        raise HTTPException(status_code=400, detail="Request contains sensitive content")

    start_time = time.time()
    trace_id = str(uuid.uuid4())
    
    # Check if model is allowed
    if gateway_key.allowed_models and len(gateway_key.allowed_models) > 0:
        if request.model not in gateway_key.allowed_models:
             raise HTTPException(status_code=403, detail=f"Access to model '{request.model}' is forbidden for this API Key") 

    # Get routing plan
    plan = await proxy_service.get_routing_plan(request.model)
    if not plan:
        raise HTTPException(status_code=404, detail=f"Model '{request.model}' not found or no providers configured.")

    provider_name = None
    try:
        # Forward request
        upstream_response, provider_name = await proxy_service.forward_request(request.model_dump(), plan)
        
        latency = (time.time() - start_time) * 1000
        
        # Parse response for logging (simplified, assuming JSON)
        usage_data = None
        try:
            resp_content = upstream_response.json()
            # Extract content for logging if possible, or log full body
            completion_text = json.dumps(resp_content) # Store full JSON response
            
            # Extract usage if available
            if "usage" in resp_content:
                usage_data = resp_content["usage"]
        except:
            completion_text = upstream_response.text

        # Background Log
        background_tasks.add_task(
            log_request,
            trace_id=trace_id,
            gateway_key_id=gateway_key.id,
            request_model=request.model,
            prompt=request.messages, # Log full messages history
            completion=completion_text,
            status_code=upstream_response.status_code,
            latency_ms=latency,
            usage=usage_data,
            key_name=gateway_key.name,
            provider_name=provider_name
        )
        
        return resp_content
        
    except Exception as e:
        latency = (time.time() - start_time) * 1000
        background_tasks.add_task(
            log_request,
            trace_id=trace_id,
            gateway_key_id=gateway_key.id,
            request_model=request.model,
            prompt=request.messages,
            completion=f"Error: {str(e)}",
            status_code=500,
            latency_ms=latency,
            key_name=gateway_key.name,
            provider_name=provider_name
        )
        raise HTTPException(status_code=502, detail=f"Upstream error: {str(e)}")

import json
