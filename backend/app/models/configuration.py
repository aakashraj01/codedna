"""
Configuration model - represents a backend configuration (chromosome)
"""

from sqlalchemy import Column, String, DateTime, JSON, Float, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from .base import Base


class Configuration(Base):
    """
    Backend configuration (chromosome in GA terms)
    
    Stores a specific backend configuration with its fitness score
    """
    __tablename__ = "configurations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    evolution_run_id = Column(UUID(as_uuid=True), ForeignKey("evolution_runs.id"), nullable=True)
    
    # Configuration as JSON (stores all genes)
    genes = Column(JSON, nullable=False)
    # {
    #   "thread_pool_size": 45,
    #   "thread_pool_max_queue_size": 5000,
    #   "db_connection_pool_size": 85,
    #   ...
    # }
    
    # Performance metrics
    fitness_score = Column(Float, nullable=True)
    
    performance_metrics = Column(JSON, nullable=True)
    # {
    #   "latency_p50": 45.2,
    #   "latency_p95": 120.5,
    #   "latency_p99": 250.3,
    #   "requests_per_second": 1250,
    #   "error_rate": 0.002,
    #   "estimated_daily_cost": 8.50
    # }
    
    # Evolution metadata
    generation = Column(Integer, nullable=True)
    is_deployed = Column(String(50), default="pending")  # pending, testing, deployed, failed
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    tested_at = Column(DateTime, nullable=True)
    deployed_at = Column(DateTime, nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="configurations")
    evolution_run = relationship("EvolutionRun", back_populates="configurations")
    
    def __repr__(self):
        return f"<Configuration(id={self.id}, generation={self.generation}, fitness={self.fitness_score})>"

