from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, func
from sqlalchemy.exc import IntegrityError
from typing import List
import uuid

from app.database import get_db
from app.routers.auth import get_current_user
from app.models import GatewayKey, Provider, ModelConfig, RequestLog, User
from app.schemas import (
    GatewayKeyCreate, GatewayKeyResponse, 
    ProviderCreate, ProviderResponse,
    ModelConfigCreate, ModelConfigResponse,
    LogResponse, LogListResponse
)

router = APIRouter(dependencies=[Depends(get_current_user)])

# --- Gateway Keys ---
@router.post("/keys", response_model=GatewayKeyResponse)
async def create_key(key_in: GatewayKeyCreate, db: AsyncSession = Depends(get_db)):
    new_key_str = f"sk-{uuid.uuid4()}"
    db_key = GatewayKey(
        key=new_key_str,
        name=key_in.name,
        allowed_models=key_in.allowed_models,
        is_active=key_in.is_active
    )
    db.add(db_key)
    await db.commit()
    await db.refresh(db_key)
    return db_key

@router.get("/keys", response_model=List[GatewayKeyResponse])
async def list_keys(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GatewayKey))
    return result.scalars().all()

@router.delete("/keys/{key_id}")
async def delete_key(key_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(GatewayKey).where(GatewayKey.id == key_id))
    await db.commit()
    return {"ok": True}

# --- Providers ---
@router.post("/providers", response_model=ProviderResponse)
async def create_provider(provider_in: ProviderCreate, db: AsyncSession = Depends(get_db)):
    try:
        db_provider = Provider(**provider_in.model_dump())
        db.add(db_provider)
        await db.commit()
        await db.refresh(db_provider)
        return db_provider
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Provider with this name already exists")

@router.get("/providers", response_model=List[ProviderResponse])
async def list_providers(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Provider))
    return result.scalars().all()

@router.delete("/providers/{provider_id}")
async def delete_provider(provider_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(Provider).where(Provider.id == provider_id))
    await db.commit()
    return {"ok": True}

# --- Model Configs ---
@router.post("/model-configs", response_model=ModelConfigResponse)
async def create_model_config(config_in: ModelConfigCreate, db: AsyncSession = Depends(get_db)):
    db_config = ModelConfig(**config_in.model_dump())
    db.add(db_config)
    await db.commit()
    await db.refresh(db_config)
    return db_config

@router.get("/model-configs", response_model=List[ModelConfigResponse])
async def list_model_configs(db: AsyncSession = Depends(get_db)):
    # Join with Provider to get provider name if needed, or just return IDs
    # For simplicity, we just return the config. Frontend can join or we enrich here.
    result = await db.execute(select(ModelConfig))
    configs = result.scalars().all()
    # Simple enrichment logic could go here if needed
    return configs

@router.delete("/model-configs/{config_id}")
async def delete_model_config(config_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(ModelConfig).where(ModelConfig.id == config_id))
    await db.commit()
    return {"ok": True}

# --- Logs ---
@router.get("/logs", response_model=LogListResponse)
async def list_logs(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    # Get total count
    total_result = await db.execute(select(func.count(RequestLog.id)))
    total = total_result.scalar()
    
    # Get items
    result = await db.execute(
        select(RequestLog).order_by(RequestLog.created_at.desc()).offset(skip).limit(limit)
    )
    items = result.scalars().all()
    
    return {"items": items, "total": total}
