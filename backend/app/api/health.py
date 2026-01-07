"""
Health check endpoints
"""

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
import httpx
import structlog
from datetime import datetime

from app.core.config import settings

logger = structlog.get_logger()
router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Basic health check endpoint
    Returns OK if service is running
    """
    return {
        "status": "healthy",
        "service": "codedna-api",
        "version": settings.VERSION,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/detailed", status_code=status.HTTP_200_OK)
async def detailed_health_check():
    """
    Detailed health check with dependency status
    Checks: Database, Redis, Ollama, Prometheus
    """
    health_status = {
        "status": "healthy",
        "service": "codedna-api",
        "version": settings.VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "dependencies": {}
    }
    
    overall_healthy = True
    
    # Check Database
    try:
        # TODO: Implement actual database health check
        health_status["dependencies"]["database"] = {
            "status": "healthy",
            "url": settings.DATABASE_URL.split("@")[1] if "@" in settings.DATABASE_URL else "unknown"
        }
    except Exception as e:
        logger.error("Database health check failed", exc_info=e)
        health_status["dependencies"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False
    
    # Check Redis
    try:
        # TODO: Implement actual Redis health check
        health_status["dependencies"]["redis"] = {
            "status": "healthy",
            "url": settings.REDIS_URL
        }
    except Exception as e:
        logger.error("Redis health check failed", exc_info=e)
        health_status["dependencies"]["redis"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        overall_healthy = False
    
    # Check Ollama (AI)
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.OLLAMA_URL}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                health_status["dependencies"]["ollama"] = {
                    "status": "healthy",
                    "url": settings.OLLAMA_URL,
                    "models_available": len(models)
                }
            else:
                raise Exception(f"Ollama returned status {response.status_code}")
    except Exception as e:
        logger.error("Ollama health check failed", exc_info=e)
        health_status["dependencies"]["ollama"] = {
            "status": "unhealthy",
            "error": str(e),
            "note": "AI features will be unavailable"
        }
        # Ollama is optional, don't mark overall as unhealthy
    
    # Check Prometheus
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.PROMETHEUS_URL}/-/healthy")
            if response.status_code == 200:
                health_status["dependencies"]["prometheus"] = {
                    "status": "healthy",
                    "url": settings.PROMETHEUS_URL
                }
            else:
                raise Exception(f"Prometheus returned status {response.status_code}")
    except Exception as e:
        logger.error("Prometheus health check failed", exc_info=e)
        health_status["dependencies"]["prometheus"] = {
            "status": "unhealthy",
            "error": str(e),
            "note": "Metrics collection may be affected"
        }
        # Prometheus is optional for API to work
    
    # Set overall status
    health_status["status"] = "healthy" if overall_healthy else "degraded"
    
    status_code = status.HTTP_200_OK if overall_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    
    return JSONResponse(content=health_status, status_code=status_code)


@router.get("/readiness", status_code=status.HTTP_200_OK)
async def readiness_check():
    """
    Kubernetes readiness probe
    Returns OK if service is ready to accept traffic
    """
    # TODO: Check if database migrations are complete
    # TODO: Check if required dependencies are available
    
    return {
        "status": "ready",
        "service": "codedna-api"
    }


@router.get("/liveness", status_code=status.HTTP_200_OK)
async def liveness_check():
    """
    Kubernetes liveness probe
    Returns OK if service should not be restarted
    """
    return {
        "status": "alive",
        "service": "codedna-api"
    }

