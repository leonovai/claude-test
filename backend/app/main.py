"""
Main FastAPI application.
"""
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.models import init_db
from app.models.schemas import StatusResponse
from app.services import llm_service
from app.api import papers, annotations, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    print("🚀 Starting up...")
    print(f"📝 App: {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"🔧 Debug mode: {settings.DEBUG}")

    # Initialize database
    print("📊 Initializing database...")
    await init_db()
    print("✅ Database initialized")

    # Check Ollama status
    print("🤖 Checking Ollama connection...")
    ollama_available = await llm_service.check_ollama_status()
    if ollama_available:
        print(f"✅ Ollama connected ({settings.OLLAMA_MODEL})")
    else:
        print("⚠️  Ollama not available - chat features may not work")

    yield

    # Shutdown
    print("👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for Interactive Scientific Papers Reader",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(papers.router, prefix=settings.API_V1_PREFIX)
app.include_router(annotations.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)


@app.get("/", response_model=StatusResponse)
async def root():
    """
    Root endpoint - health check and status.
    """
    ollama_available = await llm_service.check_ollama_status()

    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "ollama_available": ollama_available,
    }


@app.get("/health", response_model=StatusResponse)
async def health_check():
    """
    Health check endpoint.
    """
    ollama_available = await llm_service.check_ollama_status()

    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "ollama_available": ollama_available,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
