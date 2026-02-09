from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.routers import proxy, admin, dashboard, auth, security
from app.config import settings
from app.services.security import security_service
from app.database import SessionLocal

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)
    
    # Load Security Rules on Startup
    print("Loading security rules...")
    async with SessionLocal() as db:
        await security_service.load_rules(db)
    print("Security rules loaded.")
    
    yield
    # Shutdown: Close DB connection (handled by engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(proxy.router, prefix="/v1", tags=["proxy"]) # OpenAI compatible prefix
app.include_router(admin.router, prefix=f"{settings.API_V1_STR}/admin", tags=["admin"])
app.include_router(dashboard.router, prefix=f"{settings.API_V1_STR}/admin/dashboard", tags=["dashboard"])
app.include_router(security.router, prefix=f"{settings.API_V1_STR}/admin/security", tags=["security"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
