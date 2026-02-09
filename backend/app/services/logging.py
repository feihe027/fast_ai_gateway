from sqlalchemy.ext.asyncio import AsyncSession
from app.models import RequestLog
from app.database import SessionLocal
import time
import json

import tiktoken

def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

async def log_request(
    trace_id: str,
    gateway_key_id: int | None,
    request_model: str,
    prompt: str | list,
    completion: str,
    status_code: int,
    latency_ms: float,
    usage: dict | None = None,
    key_name: str | None = None,
    provider_name: str | None = None
):
    """
    Asynchronously log the request to the database.
    This should be called as a background task.
    """
    async with SessionLocal() as db:
        try:
            # Convert prompt to string if it's a list (chat history)
            prompt_str = prompt
            if not isinstance(prompt, str):
                try:
                    prompt_str = json.dumps(prompt, ensure_ascii=False)
                except:
                    prompt_str = str(prompt)
            
            # Calculate tokens
            if usage:
                p_tokens = usage.get('prompt_tokens', 0)
                c_tokens = usage.get('completion_tokens', 0)
                t_tokens = usage.get('total_tokens', p_tokens + c_tokens)
            else:
                p_tokens = count_tokens(prompt_str, request_model)
                c_tokens = count_tokens(completion, request_model)
                t_tokens = p_tokens + c_tokens
            
            log_entry = RequestLog(
                trace_id=trace_id,
                gateway_key_id=gateway_key_id,
                key_name=key_name,
                provider_name=provider_name,
                request_model=request_model,
                prompt=prompt_str,
                completion=completion,
                status_code=status_code,
                latency_ms=latency_ms,
                prompt_tokens=p_tokens,
                completion_tokens=c_tokens,
                total_tokens=t_tokens
            )
            db.add(log_entry)
            await db.commit()
        except Exception as e:
            print(f"Failed to write log: {e}")

