"""
AI-Powered Optimization API
Uses Ollama for intelligent suggestions
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
import structlog

from app.services.ai_optimizer import AIOptimizer
from app.core.genetic.chromosome import BackendConfiguration

logger = structlog.get_logger()
router = APIRouter()

# Initialize AI optimizer
ai_optimizer = AIOptimizer()


class SQLOptimizationRequest(BaseModel):
    """Request for SQL query optimization"""
    query: str
    schema: Optional[str] = None


class ConfigSuggestionRequest(BaseModel):
    """Request for configuration suggestions"""
    current_config: dict
    performance_issues: List[str]


class BottleneckAnalysisRequest(BaseModel):
    """Request for bottleneck analysis"""
    metrics: dict


@router.post("/optimize-sql")
async def optimize_sql_query(request: SQLOptimizationRequest):
    """
    Optimize SQL query using AI
    
    Returns optimized query with explanations
    """
    
    logger.info("SQL optimization requested", query_length=len(request.query))
    
    try:
        result = ai_optimizer.optimize_sql_query(
            query=request.query,
            schema=request.schema
        )
        
        return result
    
    except Exception as e:
        logger.error("SQL optimization failed", error=str(e), exc_info=e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI optimization failed: {str(e)}"
        )


@router.post("/suggest-config")
async def suggest_configuration(request: ConfigSuggestionRequest):
    """
    Get AI suggestions for configuration improvements
    
    Based on current config and observed issues
    """
    
    logger.info(
        "Configuration suggestions requested",
        issues_count=len(request.performance_issues)
    )
    
    try:
        # Convert dict to BackendConfiguration
        current_config = BackendConfiguration(**request.current_config)
        
        result = ai_optimizer.suggest_configuration(
            current_config=current_config,
            performance_issues=request.performance_issues
        )
        
        return result
    
    except Exception as e:
        logger.error("Configuration suggestion failed", error=str(e), exc_info=e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI suggestion failed: {str(e)}"
        )


@router.post("/analyze-bottleneck")
async def analyze_bottleneck(request: BottleneckAnalysisRequest):
    """
    Analyze performance metrics to identify bottlenecks
    
    Returns AI-powered bottleneck analysis
    """
    
    logger.info("Bottleneck analysis requested")
    
    try:
        result = ai_optimizer.analyze_bottleneck(request.metrics)
        
        return result
    
    except Exception as e:
        logger.error("Bottleneck analysis failed", error=str(e), exc_info=e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {str(e)}"
        )


@router.get("/health")
async def ai_health_check():
    """Check if Ollama AI is available"""
    
    try:
        # Try to connect to Ollama
        response = ai_optimizer.client.generate(
            model=ai_optimizer.model,
            prompt="Hello",
            stream=False
        )
        
        return {
            "status": "healthy",
            "model": ai_optimizer.model,
            "ollama_url": settings.OLLAMA_URL,
            "available": True
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "model": ai_optimizer.model,
            "ollama_url": settings.OLLAMA_URL,
            "available": False,
            "error": str(e)
        }

