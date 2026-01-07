"""
CodeDNA - Self-Optimizing Backend Platform
Main FastAPI Application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
import structlog

from app.core.config import settings
from app.api import health, optimization, projects, metrics, websocket, ai

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title="CodeDNA API",
    description="Self-Optimizing Backend Platform using Genetic Algorithms",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["Projects"])
app.include_router(optimization.router, prefix="/api/v1/optimization", tags=["Optimization"])
app.include_router(metrics.router, prefix="/api/v1/metrics", tags=["Metrics"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])
app.include_router(websocket.router, tags=["WebSocket"])


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("🧬 CodeDNA Starting...", environment=settings.ENVIRONMENT)
    logger.info("📊 Prometheus metrics available at /metrics")
    logger.info("📖 API documentation available at /docs")
    
    # Initialize database
    try:
        from app.models import init_db
        init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error("❌ Database initialization failed", error=str(e))
    
    # Check Ollama connection
    try:
        import httpx
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.OLLAMA_URL}/api/tags")
            if response.status_code == 200:
                logger.info("✅ Ollama connected")
            else:
                logger.warning("⚠️  Ollama connection issue")
    except Exception as e:
        logger.warning("⚠️  Ollama not available", error=str(e))
    
    # Verify Redis connection
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        logger.info("✅ Redis connected")
    except Exception as e:
        logger.warning("⚠️  Redis not available", error=str(e))
    
    logger.info("✅ CodeDNA Started Successfully!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 CodeDNA Shutting Down...")
    # TODO: Close database connections
    # TODO: Stop background tasks


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "🧬 Welcome to CodeDNA - Self-Optimizing Backend Platform",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error("Unhandled exception", 
                 exc_info=exc, 
                 path=request.url.path,
                 method=request.method)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An unexpected error occurred"
        }
    )

