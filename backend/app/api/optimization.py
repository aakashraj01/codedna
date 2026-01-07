"""
Optimization API endpoints
Trigger and manage genetic algorithm optimizations
"""

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from uuid import UUID
import structlog

from app.models import get_db, Project, EvolutionRun, Configuration, EvolutionStatus
from app.schemas.optimization import (
    OptimizationStartRequest,
    OptimizationStartResponse,
    OptimizationStatusResponse,
    OptimizationHistoryResponse,
    EvolutionHistoryPoint
)
from app.workers.tasks import run_optimization, deploy_configuration

logger = structlog.get_logger()
router = APIRouter()


@router.post("/start", status_code=status.HTTP_202_ACCEPTED, response_model=OptimizationStartResponse)
async def start_optimization(
    request: OptimizationStartRequest,
    db: Session = Depends(get_db)
):
    """
    Start a new optimization cycle
    
    Queues a Celery task to run the genetic algorithm
    """
    
    # Validate project exists
    project = db.query(Project).filter(Project.id == request.project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {request.project_id} not found"
        )
    
    logger.info(
        "Starting optimization",
        project_id=str(request.project_id),
        project_name=project.name
    )
    
    # Create evolution run
    evolution_run = EvolutionRun(
        project_id=request.project_id,
        population_size=request.population_size,
        max_generations=request.max_generations,
        mutation_rate=request.mutation_rate,
        crossover_rate=request.crossover_rate,
        status=EvolutionStatus.QUEUED
    )
    
    db.add(evolution_run)
    db.commit()
    db.refresh(evolution_run)
    
    # Queue Celery task
    task = run_optimization.delay(str(evolution_run.id))
    
    # Update evolution run with task ID
    evolution_run.celery_task_id = task.id
    db.commit()
    
    logger.info(
        "Optimization queued",
        evolution_run_id=str(evolution_run.id),
        celery_task_id=task.id
    )
    
    return OptimizationStartResponse(
        optimization_id=evolution_run.id,
        project_id=request.project_id,
        status=evolution_run.status,
        celery_task_id=task.id,
        message=f"Optimization started. Track progress at /optimization/{evolution_run.id}"
    )


@router.get("/{optimization_id}", response_model=OptimizationStatusResponse)
async def get_optimization_status(
    optimization_id: UUID,
    db: Session = Depends(get_db)
):
    """Get status of an optimization job"""
    
    evolution_run = db.query(EvolutionRun).filter(
        EvolutionRun.id == optimization_id
    ).first()
    
    if not evolution_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Optimization {optimization_id} not found"
        )
    
    # Get best fitness if available
    best_fitness = None
    if evolution_run.evolution_history:
        latest_gen = evolution_run.evolution_history[-1]
        best_fitness = latest_gen.get("max")
    
    return OptimizationStatusResponse(
        optimization_id=evolution_run.id,
        project_id=evolution_run.project_id,
        status=evolution_run.status,
        current_generation=evolution_run.current_generation,
        max_generations=evolution_run.max_generations,
        best_fitness_score=best_fitness,
        best_configuration_id=evolution_run.best_configuration_id,
        started_at=evolution_run.started_at,
        completed_at=evolution_run.completed_at,
        duration_seconds=evolution_run.duration_seconds,
        error_message=evolution_run.error_message
    )


@router.post("/{optimization_id}/stop")
async def stop_optimization(
    optimization_id: UUID,
    db: Session = Depends(get_db)
):
    """Stop a running optimization"""
    
    evolution_run = db.query(EvolutionRun).filter(
        EvolutionRun.id == optimization_id
    ).first()
    
    if not evolution_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Optimization {optimization_id} not found"
        )
    
    if evolution_run.status not in [EvolutionStatus.QUEUED, EvolutionStatus.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot stop optimization in status {evolution_run.status}"
        )
    
    # Revoke Celery task
    if evolution_run.celery_task_id:
        from app.workers.celery_app import celery_app
        celery_app.control.revoke(evolution_run.celery_task_id, terminate=True)
    
    # Update status
    evolution_run.status = EvolutionStatus.CANCELLED
    db.commit()
    
    logger.info("Optimization stopped", optimization_id=str(optimization_id))
    
    return {
        "optimization_id": str(optimization_id),
        "status": "cancelled",
        "message": "Optimization stopped successfully"
    }


@router.get("/{optimization_id}/history", response_model=OptimizationHistoryResponse)
async def get_optimization_history(
    optimization_id: UUID,
    db: Session = Depends(get_db)
):
    """Get evolution history for an optimization"""
    
    evolution_run = db.query(EvolutionRun).filter(
        EvolutionRun.id == optimization_id
    ).first()
    
    if not evolution_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Optimization {optimization_id} not found"
        )
    
    # Parse evolution history
    generations = []
    if evolution_run.evolution_history:
        for gen_data in evolution_run.evolution_history:
            generations.append(
                EvolutionHistoryPoint(
                    generation=gen_data.get("generation", 0),
                    avg=gen_data.get("avg", 0.0),
                    max=gen_data.get("max", 0.0),
                    min=gen_data.get("min", 0.0),
                    std=gen_data.get("std", 0.0)
                )
            )
    
    return OptimizationHistoryResponse(
        optimization_id=optimization_id,
        generations=generations,
        total=len(generations)
    )


@router.post("/{optimization_id}/deploy")
async def deploy_best_config(
    optimization_id: UUID,
    db: Session = Depends(get_db)
):
    """Deploy the best configuration from optimization"""
    
    evolution_run = db.query(EvolutionRun).filter(
        EvolutionRun.id == optimization_id
    ).first()
    
    if not evolution_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Optimization {optimization_id} not found"
        )
    
    if not evolution_run.best_configuration_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No best configuration available yet"
        )
    
    # Queue deployment task
    task = deploy_configuration.delay(str(evolution_run.best_configuration_id))
    
    logger.info(
        "Deploying best configuration",
        optimization_id=str(optimization_id),
        configuration_id=str(evolution_run.best_configuration_id),
        celery_task_id=task.id
    )
    
    return {
        "optimization_id": str(optimization_id),
        "configuration_id": str(evolution_run.best_configuration_id),
        "deployment_task_id": task.id,
        "status": "deploying",
        "message": "Configuration deployment started"
    }


@router.get("/project/{project_id}/latest", response_model=OptimizationStatusResponse)
async def get_latest_optimization_for_project(
    project_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get the latest (most recent) optimization run for a project
    Useful for showing active/running optimizations
    """
    
    evolution_run = db.query(EvolutionRun).filter(
        EvolutionRun.project_id == project_id
    ).order_by(EvolutionRun.created_at.desc()).first()
    
    if not evolution_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No optimizations found for project {project_id}"
        )
    
    # Get best fitness if available
    best_fitness = None
    if evolution_run.evolution_history:
        latest_gen = evolution_run.evolution_history[-1]
        best_fitness = latest_gen.get("max")
    
    return OptimizationStatusResponse(
        optimization_id=evolution_run.id,
        project_id=evolution_run.project_id,
        status=evolution_run.status,
        current_generation=evolution_run.current_generation,
        max_generations=evolution_run.max_generations,
        best_fitness_score=best_fitness,
        best_configuration_id=evolution_run.best_configuration_id,
        started_at=evolution_run.started_at,
        completed_at=evolution_run.completed_at,
        duration_seconds=evolution_run.duration_seconds,
        error_message=evolution_run.error_message
    )
