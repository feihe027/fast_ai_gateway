import httpx
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database import SessionLocal
from app.models import ModelConfig, Provider
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
import logging
import json
import random
from itertools import groupby

logger = logging.getLogger(__name__)

class ProxyService:
    async def get_routing_plan(self, virtual_model: str):
        """
        Get list of (Provider, real_model) sorted by priority (0 is highest).
        If multiple providers have the same priority, use weighted random selection.
        """
        async with SessionLocal() as db:
            result = await db.execute(
                select(ModelConfig)
                .options(selectinload(ModelConfig.provider))
                .where(ModelConfig.virtual_model == virtual_model)
                .order_by(ModelConfig.priority)
            )
            configs = result.scalars().all()
            
            # Filter active providers
            active_configs = [c for c in configs if c.provider.is_active]
            
            plan = []
            # Group by priority (0, 1, 2...)
            for priority, group in groupby(active_configs, key=lambda x: x.priority):
                group_list = list(group)
                
                # Weighted shuffle for the current priority group
                while group_list:
                    weights = [c.weight for c in group_list]
                    total_weight = sum(weights)
                    
                    if total_weight == 0:
                        # Fallback to uniform random if all weights are 0
                        chosen = random.choice(group_list)
                    else:
                        chosen = random.choices(group_list, weights=weights, k=1)[0]
                    
                    plan.append({
                        "provider_name": chosen.provider.name,
                        "base_url": chosen.provider.base_url,
                        "api_key": chosen.provider.api_key,
                        "real_model": chosen.real_model
                    })
                    group_list.remove(chosen)
            
            return plan

    async def forward_request(self, request_body: dict, routing_plan: list):
        """
        Execute request with fallback logic.
        """
        last_exception = None
        
        for plan_item in routing_plan:
            try:
                response = await self._call_provider_with_retry(request_body, plan_item)
                return response, plan_item["provider_name"]
            except Exception as e:
                logger.warning(f"Provider {plan_item['provider_name']} failed: {type(e).__name__}: {e}")
                last_exception = e
                continue # Try next provider in plan
        
        raise last_exception or Exception("No providers available or all failed.")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.NetworkError, httpx.TimeoutException, httpx.ConnectError, httpx.ReadTimeout)),
        reraise=True
    )
    async def _call_provider_with_retry(self, request_body: dict, plan_item: dict):
        """
        Call a single provider with retry logic for network errors.
        """
        # Prepare headers
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {plan_item['api_key']}"
        }
        
        # Rewrite model name in body
        payload = request_body.copy()
        payload["model"] = plan_item["real_model"]
        
        url = f"{plan_item['base_url'].rstrip('/')}/chat/completions"
        
        # Increase timeout for long generations (e.g. coding tasks)
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            # Raise for 5xx errors to trigger retry or fallback
            if response.status_code >= 500:
                response.raise_for_status()
                
            return response

proxy_service = ProxyService()
