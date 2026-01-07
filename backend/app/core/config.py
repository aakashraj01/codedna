"""
Configuration settings for CodeDNA
Uses Pydantic Settings for environment variable management
"""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "CodeDNA"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")
    VERSION: str = "0.1.0"
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://codedna:codedna_dev_password@localhost:5432/codedna",
        env="DATABASE_URL"
    )
    DB_POOL_SIZE: int = Field(default=20, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(default=10, env="DB_MAX_OVERFLOW")
    
    # Redis
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_URL"
    )
    
    # Celery
    CELERY_BROKER_URL: str = Field(
        default="redis://localhost:6379/1",
        env="CELERY_BROKER_URL"
    )
    CELERY_RESULT_BACKEND: str = Field(
        default="redis://localhost:6379/2",
        env="CELERY_RESULT_BACKEND"
    )
    
    # Ollama (AI)
    OLLAMA_URL: str = Field(
        default="http://localhost:11434",
        env="OLLAMA_URL"
    )
    OLLAMA_MODEL: str = Field(
        default="llama3.2:3b",
        env="OLLAMA_MODEL"
    )
    
    # Prometheus
    PROMETHEUS_URL: str = Field(
        default="http://localhost:9090",
        env="PROMETHEUS_URL"
    )
    
    # Genetic Algorithm Configuration
    GA_POPULATION_SIZE: int = Field(default=20, env="GA_POPULATION_SIZE")
    GA_GENERATIONS: int = Field(default=50, env="GA_GENERATIONS")
    GA_MUTATION_RATE: float = Field(default=0.15, env="GA_MUTATION_RATE")
    GA_CROSSOVER_RATE: float = Field(default=0.7, env="GA_CROSSOVER_RATE")
    GA_TOURNAMENT_SIZE: int = Field(default=3, env="GA_TOURNAMENT_SIZE")
    GA_ELITISM_COUNT: int = Field(default=2, env="GA_ELITISM_COUNT")
    
    # Optimization Configuration
    OPTIMIZATION_TEST_DURATION: int = Field(
        default=300,  # 5 minutes - production default
        env="OPTIMIZATION_TEST_DURATION",
        description="How long to test each configuration (seconds)"
    )
    
    # Metrics Collection Window
    METRICS_COLLECTION_WINDOW: int = Field(
        default=120,  # 2 minutes - good balance
        env="METRICS_COLLECTION_WINDOW",
        description="Prometheus query time window (seconds). Minimum 60s for accurate rate calculations."
    )
    OPTIMIZATION_CANARY_PERCENTAGE: int = Field(
        default=5,  # Start with 5% traffic
        env="OPTIMIZATION_CANARY_PERCENTAGE"
    )
    OPTIMIZATION_ROLLBACK_THRESHOLD: float = Field(
        default=0.20,  # Rollback if metrics degrade > 20%
        env="OPTIMIZATION_ROLLBACK_THRESHOLD"
    )
    
    # Fitness Function Weights
    FITNESS_WEIGHT_LATENCY: float = Field(default=0.4, env="FITNESS_WEIGHT_LATENCY")
    FITNESS_WEIGHT_COST: float = Field(default=0.3, env="FITNESS_WEIGHT_COST")
    FITNESS_WEIGHT_RELIABILITY: float = Field(default=0.3, env="FITNESS_WEIGHT_RELIABILITY")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()

