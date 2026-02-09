from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from app.database import get_db
from app.models import RequestLog, GatewayKey
from app.routers.auth import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])

@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    # 1. Total Requests
    total_requests_res = await db.execute(select(func.count(RequestLog.id)))
    total_requests = total_requests_res.scalar() or 0

    # 2. Active Keys
    active_keys_res = await db.execute(select(func.count(GatewayKey.id)).where(GatewayKey.is_active == True))
    active_keys = active_keys_res.scalar() or 0

    # 3. Total Tokens
    total_tokens_res = await db.execute(select(func.sum(RequestLog.total_tokens)))
    total_tokens = total_tokens_res.scalar() or 0
    
    # 4. Avg Latency
    avg_latency_res = await db.execute(select(func.avg(RequestLog.latency_ms)))
    avg_latency = avg_latency_res.scalar() or 0

    return {
        "total_requests": total_requests,
        "active_keys": active_keys,
        "total_tokens": total_tokens,
        "avg_latency": round(avg_latency, 2)
    }

@router.get("/stats/chart")
async def get_chart_data(days: int = 30, interval: str = 'day', db: AsyncSession = Depends(get_db)):
    # Group by date for the last N days
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # SQLite uses strftime for date grouping
    if interval == 'hour':
        date_format = '%Y-%m-%d %H:00'
    else:
        date_format = '%Y-%m-%d'

    stmt = (
        select(
            func.strftime(date_format, RequestLog.created_at).label('date'),
            func.count(RequestLog.id).label('count'),
            func.sum(RequestLog.total_tokens).label('tokens')
        )
        .where(RequestLog.created_at >= start_date)
        .group_by('date')
        .order_by('date')
    )
    
    result = await db.execute(stmt)
    data = result.all()
    
    return [
        {"date": row.date, "count": row.count, "tokens": row.tokens or 0} 
        for row in data
    ]

@router.get("/stats/models")
async def get_model_stats(db: AsyncSession = Depends(get_db)):
    # Group by model
    stmt = (
        select(
            RequestLog.request_model.label('model'),
            func.count(RequestLog.id).label('count'),
            func.sum(RequestLog.total_tokens).label('tokens')
        )
        .group_by(RequestLog.request_model)
        .order_by(func.sum(RequestLog.total_tokens).desc())
    )
    
    result = await db.execute(stmt)
    data = result.all()
    
    return [
        {"model": row.model, "count": row.count, "tokens": row.tokens or 0} 
        for row in data
    ]
