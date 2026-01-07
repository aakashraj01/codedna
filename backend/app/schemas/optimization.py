"""
Pydantic schemas for Optimization API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

from app.models.evolution_run import EvolutionStatus


class OptimizationStartRequest(BaseModel):
    """Schema for starting an optimization"""
    project_id: UUID
    population_size: Optional[int] = Field(default=20, ge=5, le=100)
    max_generations: Optional[int] = Field(default=50, ge=5, le=200)
    mutation_rate: Optional[float] = Field(default=0.15, ge=0.0, le=1.0)
    crossover_rate: Optional[float] = Field(default=0.7, ge=0.0, le=1.0)


class OptimizationStartResponse(BaseModel):
    """Schema for optimization start response"""
    optimization_id: UUID
    project_id: UUID
    status: EvolutionStatus
    celery_task_id: Optional[str]
    message: str


class OptimizationStatusResponse(BaseModel):
    """Schema for optimization status"""
    optimization_id: UUID
    project_id: UUID
    status: EvolutionStatus
    current_generation: int
    max_generations: int
    best_fitness_score: Optional[float]
    best_configuration_id: Optional[UUID]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    duration_seconds: Optional[float]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


class EvolutionHistoryPoint(BaseModel):
    """Single point in evolution history"""
    generation: int
    avg: float
    max: float
    min: float
    std: Optional[float]


class OptimizationHistoryResponse(BaseModel):
    """Schema for optimization history"""
    optimization_id: UUID
    generations: List[EvolutionHistoryPoint]
    total: int

