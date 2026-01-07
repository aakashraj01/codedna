"""
Evolution Run model - represents a single GA optimization run
"""

from sqlalchemy import Column, String, DateTime, JSON, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

from .base import Base


class EvolutionStatus(str, enum.Enum):
    """Evolution run status"""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class EvolutionRun(Base):
    """
    Evolution run - tracks a single genetic algorithm optimization session
    """
    __tablename__ = "evolution_runs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    
    # Evolution parameters
    population_size = Column(Integer, nullable=False)
    max_generations = Column(Integer, nullable=False)
    mutation_rate = Column(JSON, nullable=False)  # Can be float or adaptive
    crossover_rate = Column(JSON, nullable=False)
    
    # Progress
    current_generation = Column(Integer, default=0)
    best_fitness_score = Column(JSON, nullable=True)  # Track best per generation
    
    # Results
    best_configuration_id = Column(UUID(as_uuid=True), nullable=True)
    evolution_history = Column(JSON, nullable=True)
    # [
    #   {"generation": 1, "avg": 0.45, "max": 0.62, "min": 0.32},
    #   {"generation": 2, "avg": 0.52, "max": 0.71, "min": 0.38},
    #   ...
    # ]
    
    # Status
    status = Column(SQLEnum(EvolutionStatus), default=EvolutionStatus.QUEUED, nullable=False)
    error_message = Column(String(1000), nullable=True)
    
    # Celery task ID
    celery_task_id = Column(String(255), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="evolution_runs")
    configurations = relationship("Configuration", back_populates="evolution_run", cascade="all, delete-orphan")
    
    @property
    def duration_seconds(self):
        """Calculate run duration"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (datetime.utcnow() - self.started_at).total_seconds()
        return None
    
    def __repr__(self):
        return f"<EvolutionRun(id={self.id}, status='{self.status}', generation={self.current_generation}/{self.max_generations})>"

