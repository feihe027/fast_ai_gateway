from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from typing import List

from app.database import get_db
from app.models import IPRule, SensitiveWord
from app.schemas import (
    IPRuleCreate, IPRuleResponse,
    SensitiveWordCreate, SensitiveWordResponse
)
from app.routers.auth import get_current_user
from app.services.security import security_service

router = APIRouter(dependencies=[Depends(get_current_user)])

# --- IP Rules ---
@router.get("/ip-rules", response_model=List[IPRuleResponse])
async def list_ip_rules(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(IPRule).order_by(IPRule.created_at.desc()))
    return result.scalars().all()

@router.post("/ip-rules", response_model=IPRuleResponse)
async def create_ip_rule(rule_in: IPRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        db_rule = IPRule(**rule_in.model_dump())
        db.add(db_rule)
        await db.commit()
        await db.refresh(db_rule)
        # Reload cache
        await security_service.load_rules(db)
        return db_rule
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="IP rule already exists")

@router.delete("/ip-rules/{rule_id}")
async def delete_ip_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    rule = await db.get(IPRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    await db.delete(rule)
    await db.commit()
    # Reload cache
    await security_service.load_rules(db)
    return {"ok": True}

# --- Sensitive Words ---
@router.get("/sensitive-words", response_model=List[SensitiveWordResponse])
async def list_sensitive_words(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SensitiveWord).order_by(SensitiveWord.created_at.desc()))
    return result.scalars().all()

@router.post("/sensitive-words", response_model=SensitiveWordResponse)
async def create_sensitive_word(word_in: SensitiveWordCreate, db: AsyncSession = Depends(get_db)):
    try:
        db_word = SensitiveWord(**word_in.model_dump())
        db.add(db_word)
        await db.commit()
        await db.refresh(db_word)
        # Reload cache
        await security_service.load_rules(db)
        return db_word
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Word already exists")

@router.delete("/sensitive-words/{word_id}")
async def delete_sensitive_word(word_id: int, db: AsyncSession = Depends(get_db)):
    word = await db.get(SensitiveWord, word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")
    await db.delete(word)
    await db.commit()
    # Reload cache
    await security_service.load_rules(db)
    return {"ok": True}
