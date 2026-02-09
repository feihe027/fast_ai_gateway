from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
class Provider(Base):
    __tablename__ = "providers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    base_url = Column(String)
    api_key = Column(String)
    is_active = Column(Boolean, default=True)

    model_configs = relationship("ModelConfig", back_populates="provider")

class ModelConfig(Base):
    __tablename__ = "model_configs"

    id = Column(Integer, primary_key=True, index=True)
    virtual_model = Column(String, index=True) # e.g., "gpt-4-unified"
    provider_id = Column(Integer, ForeignKey("providers.id"))
    real_model = Column(String) # e.g., "gpt-4"
    priority = Column(Integer, default=0) # 0 is highest
    weight = Column(Integer, default=1)

    provider = relationship("Provider", back_populates="model_configs")

class GatewayKey(Base):
    __tablename__ = "gateway_keys"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    name = Column(String)
    allowed_models = Column(JSON) # List of allowed virtual_models
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class IPRule(Base):
    __tablename__ = "ip_rules"

    id = Column(Integer, primary_key=True, index=True)
    ip = Column(String, unique=True, index=True)
    type = Column(String) # "allow" or "block"
    comment = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SensitiveWord(Base):
    __tablename__ = "sensitive_words"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, unique=True, index=True)
    is_regex = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class RequestLog(Base):
    __tablename__ = "request_logs"

    id = Column(Integer, primary_key=True, index=True)
    trace_id = Column(String, index=True)
    gateway_key_id = Column(Integer, ForeignKey("gateway_keys.id"), nullable=True)
    key_name = Column(String, nullable=True)
    provider_name = Column(String, nullable=True)
    request_model = Column(String)
    prompt = Column(Text)
    completion = Column(Text)
    status_code = Column(Integer)
    latency_ms = Column(Float)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
