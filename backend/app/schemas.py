from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime

# Security Schemas
class IPRuleBase(BaseModel):
    ip: str
    type: str # allow, block
    comment: Optional[str] = None

class IPRuleCreate(IPRuleBase):
    pass

class IPRuleResponse(IPRuleBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class SensitiveWordBase(BaseModel):
    word: str
    is_regex: bool = False

class SensitiveWordCreate(SensitiveWordBase):
    pass

class SensitiveWordResponse(SensitiveWordBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Provider Schemas
class ProviderBase(BaseModel):
    name: str
    base_url: str
    api_key: str
    is_active: bool = True

class ProviderCreate(ProviderBase):
    pass

class ProviderResponse(ProviderBase):
    id: int
    class Config:
        from_attributes = True

# Model Config Schemas
class ModelConfigBase(BaseModel):
    virtual_model: str
    provider_id: int
    real_model: str
    priority: int = 0
    weight: int = 1

class ModelConfigCreate(ModelConfigBase):
    pass

class ModelConfigResponse(ModelConfigBase):
    id: int
    provider_name: Optional[str] = None # Enriched field
    class Config:
        from_attributes = True

# Gateway Key Schemas
class GatewayKeyBase(BaseModel):
    name: str
    allowed_models: List[str] = []
    is_active: bool = True

class GatewayKeyCreate(GatewayKeyBase):
    pass # key is auto-generated

class GatewayKeyResponse(GatewayKeyBase):
    id: int
    key: str
    created_at: datetime
    class Config:
        from_attributes = True

# Chat Completion Request (OpenAI Compatible)
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 1.0
    top_p: Optional[float] = 1.0
    n: Optional[int] = 1
    stream: Optional[bool] = False
    max_tokens: Optional[int] = None
    # Add other fields as needed

# Log Schema
class LogResponse(BaseModel):
    id: int
    trace_id: str
    request_model: str
    key_name: Optional[str] = None
    provider_name: Optional[str] = None
    status_code: int
    latency_ms: float
    created_at: datetime
    prompt: str
    completion: str
    prompt_tokens: Optional[int] = 0
    completion_tokens: Optional[int] = 0
    total_tokens: Optional[int] = 0
    class Config:
        from_attributes = True

class LogListResponse(BaseModel):
    items: List[LogResponse]
    total: int
