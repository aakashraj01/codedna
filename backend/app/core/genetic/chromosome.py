"""
Chromosome (Configuration) Representation
Represents a backend configuration as genetic material
"""

from dataclasses import dataclass, asdict
from typing import Dict, Any
import random


@dataclass
class BackendConfiguration:
    """
    Represents a backend configuration (chromosome in genetic algorithm terms)
    
    Each attribute is a "gene" that can be evolved through genetic operations.
    """
    
    # Thread Pool Configuration
    thread_pool_size: int  # Number of worker threads
    thread_pool_max_queue_size: int  # Maximum queue size
    
    # Database Configuration
    db_connection_pool_size: int  # Number of database connections
    db_connection_timeout_ms: int  # Connection timeout
    db_query_timeout_ms: int  # Query timeout
    db_batch_size: int  # Batch size for bulk operations
    
    # Cache Configuration
    cache_ttl_seconds: int  # Time-to-live for cache entries
    cache_max_memory_mb: int  # Maximum cache memory
    cache_strategy: str  # Eviction strategy: LRU, LFU, ARC, FIFO
    cache_eviction_threshold: float  # When to start evicting (0.0-1.0)
    
    # API Configuration
    api_rate_limit_per_minute: int  # Requests per minute per user
    api_timeout_ms: int  # API request timeout
    api_retry_attempts: int  # Number of retry attempts
    api_circuit_breaker_threshold: int  # Failures before circuit opens
    
    # Performance Tracking
    fitness_score: float = 0.0  # Calculated fitness
    generation: int = 0  # Which generation this config belongs to
    
    @classmethod
    def random(cls, generation: int = 0) -> 'BackendConfiguration':
        """
        Generate a random configuration
        Used for initializing the population
        """
        return cls(
            # Thread Pool (5-100 threads)
            thread_pool_size=random.randint(5, 100),
            thread_pool_max_queue_size=random.randint(100, 10000),
            
            # Database (10-200 connections)
            db_connection_pool_size=random.randint(10, 200),
            db_connection_timeout_ms=random.randint(1000, 30000),
            db_query_timeout_ms=random.randint(1000, 60000),
            db_batch_size=random.randint(10, 5000),
            
            # Cache (60s - 2 hours TTL, 64MB - 2GB memory)
            cache_ttl_seconds=random.randint(60, 7200),
            cache_max_memory_mb=random.randint(64, 2048),
            cache_strategy=random.choice(['LRU', 'LFU', 'ARC', 'FIFO']),
            cache_eviction_threshold=round(random.uniform(0.7, 0.95), 2),
            
            # API (100-10000 req/min, 1s-30s timeout)
            api_rate_limit_per_minute=random.randint(100, 10000),
            api_timeout_ms=random.randint(1000, 30000),
            api_retry_attempts=random.randint(0, 5),
            api_circuit_breaker_threshold=random.randint(5, 100),
            
            # Metadata
            generation=generation
        )
    
    @classmethod
    def from_genes(cls, genes: list, generation: int = 0) -> 'BackendConfiguration':
        """
        Create configuration from gene array (for DEAP integration)
        
        Gene order:
        0: thread_pool_size
        1: thread_pool_max_queue_size
        2: db_connection_pool_size
        3: db_connection_timeout_ms
        4: db_query_timeout_ms
        5: db_batch_size
        6: cache_ttl_seconds
        7: cache_max_memory_mb
        8: cache_strategy (encoded as int: 0=LRU, 1=LFU, 2=ARC, 3=FIFO)
        9: cache_eviction_threshold (scaled from 70-95 to 0.70-0.95)
        10: api_rate_limit_per_minute
        11: api_timeout_ms
        12: api_retry_attempts
        13: api_circuit_breaker_threshold
        """
        
        cache_strategies = ['LRU', 'LFU', 'ARC', 'FIFO']
        
        return cls(
            thread_pool_size=int(genes[0]),
            thread_pool_max_queue_size=int(genes[1]),
            db_connection_pool_size=int(genes[2]),
            db_connection_timeout_ms=int(genes[3]),
            db_query_timeout_ms=int(genes[4]),
            db_batch_size=int(genes[5]),
            cache_ttl_seconds=int(genes[6]),
            cache_max_memory_mb=int(genes[7]),
            cache_strategy=cache_strategies[int(genes[8]) % len(cache_strategies)],
            cache_eviction_threshold=round(genes[9] / 100.0, 2),
            api_rate_limit_per_minute=int(genes[10]),
            api_timeout_ms=int(genes[11]),
            api_retry_attempts=int(genes[12]),
            api_circuit_breaker_threshold=int(genes[13]),
            generation=generation
        )
    
    def to_genes(self) -> list:
        """
        Convert configuration to gene array (for DEAP)
        """
        cache_strategies = ['LRU', 'LFU', 'ARC', 'FIFO']
        cache_strategy_index = cache_strategies.index(self.cache_strategy)
        
        return [
            self.thread_pool_size,
            self.thread_pool_max_queue_size,
            self.db_connection_pool_size,
            self.db_connection_timeout_ms,
            self.db_query_timeout_ms,
            self.db_batch_size,
            self.cache_ttl_seconds,
            self.cache_max_memory_mb,
            cache_strategy_index,
            int(self.cache_eviction_threshold * 100),
            self.api_rate_limit_per_minute,
            self.api_timeout_ms,
            self.api_retry_attempts,
            self.api_circuit_breaker_threshold
        ]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return asdict(self)
    
    def to_env_vars(self) -> Dict[str, str]:
        """
        Convert configuration to environment variables
        Used for deploying the configuration
        """
        return {
            'THREAD_POOL_SIZE': str(self.thread_pool_size),
            'THREAD_POOL_MAX_QUEUE_SIZE': str(self.thread_pool_max_queue_size),
            'DB_POOL_SIZE': str(self.db_connection_pool_size),
            'DB_CONNECTION_TIMEOUT_MS': str(self.db_connection_timeout_ms),
            'DB_QUERY_TIMEOUT_MS': str(self.db_query_timeout_ms),
            'DB_BATCH_SIZE': str(self.db_batch_size),
            'CACHE_TTL': str(self.cache_ttl_seconds),
            'CACHE_MAX_MEMORY_MB': str(self.cache_max_memory_mb),
            'CACHE_STRATEGY': self.cache_strategy,
            'CACHE_EVICTION_THRESHOLD': str(self.cache_eviction_threshold),
            'API_RATE_LIMIT': str(self.api_rate_limit_per_minute),
            'API_TIMEOUT_MS': str(self.api_timeout_ms),
            'API_RETRY_ATTEMPTS': str(self.api_retry_attempts),
            'API_CIRCUIT_BREAKER_THRESHOLD': str(self.api_circuit_breaker_threshold),
        }
    
    def __repr__(self) -> str:
        return (
            f"BackendConfiguration(gen={self.generation}, "
            f"threads={self.thread_pool_size}, "
            f"db_pool={self.db_connection_pool_size}, "
            f"cache={self.cache_strategy}, "
            f"fitness={self.fitness_score:.4f})"
        )

