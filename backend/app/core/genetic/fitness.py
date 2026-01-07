"""
Fitness Evaluation for Backend Configurations
Determines how "good" a configuration is based on real performance metrics
"""

from typing import Dict, Any, Tuple
import structlog
from dataclasses import dataclass

from app.core.config import settings
from .chromosome import BackendConfiguration

logger = structlog.get_logger()


@dataclass
class PerformanceMetrics:
    """Performance metrics collected from a test run"""
    
    # Latency metrics (milliseconds)
    latency_p50: float
    latency_p95: float
    latency_p99: float
    avg_latency: float
    
    # Throughput
    requests_per_second: float
    
    # Reliability
    error_rate: float  # 0.0 to 1.0
    uptime: float  # 0.0 to 1.0
    
    # Resource usage
    cpu_usage: float  # 0.0 to 1.0
    memory_usage: float  # 0.0 to 1.0
    
    # Cost (estimated daily cost in USD)
    estimated_daily_cost: float
    
    # Test metadata
    test_duration_seconds: int
    total_requests: int


class FitnessEvaluator:
    """
    Evaluates the fitness of backend configurations
    
    Fitness is calculated based on multiple objectives:
    - Performance (lower latency = better)
    - Cost (lower cost = better)
    - Reliability (higher uptime, lower errors = better)
    """
    
    def __init__(self):
        self.weight_latency = settings.FITNESS_WEIGHT_LATENCY
        self.weight_cost = settings.FITNESS_WEIGHT_COST
        self.weight_reliability = settings.FITNESS_WEIGHT_RELIABILITY
        
        logger.info(
            "FitnessEvaluator initialized",
            weight_latency=self.weight_latency,
            weight_cost=self.weight_cost,
            weight_reliability=self.weight_reliability
        )
    
    def calculate_fitness(
        self, 
        config: BackendConfiguration, 
        metrics: PerformanceMetrics
    ) -> float:
        """
        Calculate overall fitness score for a configuration
        
        Returns a score between 0.0 and 1.0 (higher is better)
        
        Formula:
        fitness = (performance_score * weight_latency) +
                  (cost_score * weight_cost) +
                  (reliability_score * weight_reliability)
        """
        
        # Calculate individual scores
        performance_score = self._calculate_performance_score(metrics)
        cost_score = self._calculate_cost_score(metrics)
        reliability_score = self._calculate_reliability_score(metrics)
        
        # Weighted combination
        fitness = (
            performance_score * self.weight_latency +
            cost_score * self.weight_cost +
            reliability_score * self.weight_reliability
        )
        
        # Apply penalties for invalid configurations
        fitness = self._apply_penalties(config, metrics, fitness)
        
        logger.debug(
            "Fitness calculated",
            config_id=id(config),
            performance=f"{performance_score:.4f}",
            cost=f"{cost_score:.4f}",
            reliability=f"{reliability_score:.4f}",
            final_fitness=f"{fitness:.4f}"
        )
        
        return round(fitness, 6)
    
    def _calculate_performance_score(self, metrics: PerformanceMetrics) -> float:
        """
        Calculate performance score based on latency
        
        Lower latency = higher score
        Uses P95 latency as primary metric (more stable than P99)
        """
        
        # Reference latency targets (in ms)
        EXCELLENT_LATENCY = 50  # < 50ms is excellent
        ACCEPTABLE_LATENCY = 200  # < 200ms is acceptable
        POOR_LATENCY = 1000  # > 1000ms is poor
        
        p95_latency = metrics.latency_p95
        
        if p95_latency <= EXCELLENT_LATENCY:
            score = 1.0
        elif p95_latency <= ACCEPTABLE_LATENCY:
            # Linear interpolation between excellent and acceptable
            score = 0.8 + (0.2 * (ACCEPTABLE_LATENCY - p95_latency) / 
                          (ACCEPTABLE_LATENCY - EXCELLENT_LATENCY))
        elif p95_latency <= POOR_LATENCY:
            # Linear interpolation between acceptable and poor
            score = 0.3 + (0.5 * (POOR_LATENCY - p95_latency) / 
                          (POOR_LATENCY - ACCEPTABLE_LATENCY))
        else:
            # Exponentially decreasing score for very poor latency
            score = 0.3 * (POOR_LATENCY / p95_latency)
        
        return max(0.0, min(1.0, score))
    
    def _calculate_cost_score(self, metrics: PerformanceMetrics) -> float:
        """
        Calculate cost efficiency score
        
        Lower cost = higher score
        Considers throughput as well (cost per request)
        """
        
        # Reference cost targets (daily USD)
        EXCELLENT_COST = 5.0  # < $5/day is excellent
        ACCEPTABLE_COST = 20.0  # < $20/day is acceptable
        POOR_COST = 100.0  # > $100/day is poor
        
        daily_cost = metrics.estimated_daily_cost
        
        # Calculate cost per request
        total_daily_requests = metrics.requests_per_second * 86400  # 24h
        cost_per_million_requests = (daily_cost / total_daily_requests) * 1_000_000 if total_daily_requests > 0 else float('inf')
        
        if daily_cost <= EXCELLENT_COST:
            score = 1.0
        elif daily_cost <= ACCEPTABLE_COST:
            score = 0.7 + (0.3 * (ACCEPTABLE_COST - daily_cost) / 
                          (ACCEPTABLE_COST - EXCELLENT_COST))
        elif daily_cost <= POOR_COST:
            score = 0.3 + (0.4 * (POOR_COST - daily_cost) / 
                          (POOR_COST - ACCEPTABLE_COST))
        else:
            score = 0.3 * (POOR_COST / daily_cost)
        
        return max(0.0, min(1.0, score))
    
    def _calculate_reliability_score(self, metrics: PerformanceMetrics) -> float:
        """
        Calculate reliability score
        
        Higher uptime + lower error rate = higher score
        """
        
        # Error rate component (0.0 = no errors, 1.0 = all errors)
        # Acceptable error rate: < 0.5%
        ACCEPTABLE_ERROR_RATE = 0.005
        
        if metrics.error_rate <= ACCEPTABLE_ERROR_RATE:
            error_score = 1.0
        else:
            # Exponential penalty for high error rates
            error_score = max(0.0, 1.0 - (metrics.error_rate / 0.1))
        
        # Uptime component (0.0 = always down, 1.0 = always up)
        uptime_score = metrics.uptime
        
        # Combine (error rate is more critical)
        reliability_score = (uptime_score * 0.4) + (error_score * 0.6)
        
        return max(0.0, min(1.0, reliability_score))
    
    def _apply_penalties(
        self, 
        config: BackendConfiguration, 
        metrics: PerformanceMetrics, 
        base_fitness: float
    ) -> float:
        """
        Apply penalties for invalid/dangerous configurations
        """
        
        fitness = base_fitness
        
        # Penalty for resource overuse
        if metrics.cpu_usage > 0.9:
            fitness *= 0.7  # 30% penalty for CPU > 90%
            logger.warning("High CPU usage penalty applied", cpu=metrics.cpu_usage)
        
        if metrics.memory_usage > 0.9:
            fitness *= 0.7  # 30% penalty for memory > 90%
            logger.warning("High memory usage penalty applied", memory=metrics.memory_usage)
        
        # Penalty for very high error rates (safety)
        if metrics.error_rate > 0.05:  # > 5% errors
            fitness *= 0.5  # 50% penalty
            logger.warning("High error rate penalty applied", error_rate=metrics.error_rate)
        
        # Penalty for extreme configurations (likely invalid)
        if config.thread_pool_size > 200:
            fitness *= 0.9  # Too many threads
        
        if config.db_connection_pool_size > 500:
            fitness *= 0.9  # Too many DB connections
        
        # Bonus for efficient resource usage
        if metrics.cpu_usage < 0.5 and metrics.requests_per_second > 1000:
            fitness *= 1.1  # 10% bonus for high throughput with low CPU
        
        return min(1.0, fitness)  # Cap at 1.0
    
    def compare_configurations(
        self, 
        config1: BackendConfiguration, 
        metrics1: PerformanceMetrics,
        config2: BackendConfiguration,
        metrics2: PerformanceMetrics
    ) -> Dict[str, Any]:
        """
        Compare two configurations and return detailed analysis
        """
        
        fitness1 = self.calculate_fitness(config1, metrics1)
        fitness2 = self.calculate_fitness(config2, metrics2)
        
        improvement = ((fitness2 - fitness1) / fitness1 * 100) if fitness1 > 0 else 0
        
        return {
            "config1_fitness": fitness1,
            "config2_fitness": fitness2,
            "improvement_percentage": round(improvement, 2),
            "winner": "config2" if fitness2 > fitness1 else "config1",
            "metrics_comparison": {
                "latency": {
                    "config1": metrics1.latency_p95,
                    "config2": metrics2.latency_p95,
                    "improvement": f"{((metrics1.latency_p95 - metrics2.latency_p95) / metrics1.latency_p95 * 100):.2f}%"
                },
                "cost": {
                    "config1": metrics1.estimated_daily_cost,
                    "config2": metrics2.estimated_daily_cost,
                    "improvement": f"{((metrics1.estimated_daily_cost - metrics2.estimated_daily_cost) / metrics1.estimated_daily_cost * 100):.2f}%"
                },
                "error_rate": {
                    "config1": metrics1.error_rate,
                    "config2": metrics2.error_rate,
                    "improvement": f"{((metrics1.error_rate - metrics2.error_rate) / metrics1.error_rate * 100):.2f}%" if metrics1.error_rate > 0 else "N/A"
                }
            }
        }

