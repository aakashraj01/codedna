"""
Project model - represents an optimization project
"""

from sqlalchemy import Column, String, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

from .base import Base


class ProjectStatus(str, enum.Enum):
    """Project status enumeration"""
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


class Project(Base):
    """
    Optimization project
    
    A project represents a backend service being optimized by CodeDNA
    """
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
    
    # Target service
    target_service_name = Column(String(255), nullable=False)
    target_service_url = Column(String(500), nullable=False)
    
    # Optimization settings
    optimization_config = Column(JSON, nullable=True, default={})
    # {
    #   "population_size": 20,
    #   "generations": 50,
    #   "mutation_rate": 0.15,
    #   "crossover_rate": 0.7,
    #   "fitness_weights": {"latency": 0.4, "cost": 0.3, "reliability": 0.3}
    # }
    
    # Current state
    current_configuration_id = Column(UUID(as_uuid=True), nullable=True)
    best_configuration_id = Column(UUID(as_uuid=True), nullable=True)
    
    # Status
    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.ACTIVE, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    configurations = relationship("Configuration", back_populates="project", cascade="all, delete-orphan")
    evolution_runs = relationship("EvolutionRun", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"

