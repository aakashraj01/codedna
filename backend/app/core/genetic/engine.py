"""
Genetic Algorithm Engine - The Heart of CodeDNA
Uses DEAP library with custom operators for backend optimization
"""

import random
from typing import List, Tuple, Callable, Dict, Any
from deap import base, creator, tools, algorithms
import structlog
import numpy as np

from app.core.config import settings
from .chromosome import BackendConfiguration
from .fitness import FitnessEvaluator, PerformanceMetrics

logger = structlog.get_logger()


class GeneticOptimizer:
    """
    Genetic Algorithm optimizer for backend configurations
    
    Uses DEAP library as foundation with custom:
    - Fitness function (multi-objective: latency, cost, reliability)
    - Mutation operators (safe mutations with constraints)
    - Crossover operators (config-aware crossover)
    - Selection strategy (tournament with elitism)
    """
    
    def __init__(
        self,
        population_size: int = None,
        generations: int = None,
        mutation_rate: float = None,
        crossover_rate: float = None,
        performance_evaluator: Callable[[BackendConfiguration], PerformanceMetrics] = None
    ):
        """
        Initialize the genetic algorithm
        
        Args:
            population_size: Number of configurations in each generation
            generations: Number of generations to evolve
            mutation_rate: Probability of mutation (0.0 to 1.0)
            crossover_rate: Probability of crossover (0.0 to 1.0)
            performance_evaluator: Function that tests a config and returns metrics
        """
        
        self.population_size = population_size or settings.GA_POPULATION_SIZE
        self.generations = generations or settings.GA_GENERATIONS
        self.mutation_rate = mutation_rate or settings.GA_MUTATION_RATE
        self.crossover_rate = crossover_rate or settings.GA_CROSSOVER_RATE
        self.tournament_size = settings.GA_TOURNAMENT_SIZE
        self.elitism_count = settings.GA_ELITISM_COUNT
        
        self.performance_evaluator = performance_evaluator
        self.fitness_evaluator = FitnessEvaluator()
        
        # Statistics tracking
        self.stats_history = []
        self.best_individual = None
        self.hall_of_fame = []
        
        # Callback for progress updates
        self.generation_callback = None
        
        # Setup DEAP
        self._setup_deap()
        
        logger.info(
            "🧬 GeneticOptimizer initialized",
            population_size=self.population_size,
            generations=self.generations,
            mutation_rate=self.mutation_rate,
            crossover_rate=self.crossover_rate
        )
    
    def _setup_deap(self):
        """Setup DEAP framework with custom configuration"""
        
        # Create fitness class (maximize fitness score)
        if not hasattr(creator, "FitnessMax"):
            creator.create("FitnessMax", base.Fitness, weights=(1.0,))
        
        # Create individual class
        if not hasattr(creator, "Individual"):
            creator.create("Individual", list, fitness=creator.FitnessMax)
        
        # Create toolbox
        self.toolbox = base.Toolbox()
        
        # Register gene generation functions
        # Gene boundaries: [min, max]
        gene_bounds = [
            (5, 100),       # 0: thread_pool_size
            (100, 10000),   # 1: thread_pool_max_queue_size
            (10, 200),      # 2: db_connection_pool_size
            (1000, 30000),  # 3: db_connection_timeout_ms
            (1000, 60000),  # 4: db_query_timeout_ms
            (10, 5000),     # 5: db_batch_size
            (60, 7200),     # 6: cache_ttl_seconds
            (64, 2048),     # 7: cache_max_memory_mb
            (0, 3),         # 8: cache_strategy (0=LRU, 1=LFU, 2=ARC, 3=FIFO)
            (70, 95),       # 9: cache_eviction_threshold (70-95%)
            (100, 10000),   # 10: api_rate_limit_per_minute
            (1000, 30000),  # 11: api_timeout_ms
            (0, 5),         # 12: api_retry_attempts
            (5, 100)        # 13: api_circuit_breaker_threshold
        ]
        
        self.gene_bounds = gene_bounds
        
        # Register attribute generators
        for i, (low, high) in enumerate(gene_bounds):
            self.toolbox.register(f"attr_{i}", random.randint, low, high)
        
        # Register individual generator
        def create_individual():
            return creator.Individual([
                self.toolbox.__getattribute__(f"attr_{i}")()
                for i in range(len(gene_bounds))
            ])
        
        self.toolbox.register("individual", create_individual)
        
        # Register population generator
        self.toolbox.register("population", tools.initRepeat, list, self.toolbox.individual)
        
        # Register genetic operators
        self.toolbox.register("evaluate", self._evaluate_individual)
        self.toolbox.register("mate", self._custom_crossover)
        self.toolbox.register("mutate", self._custom_mutate)
        self.toolbox.register("select", tools.selTournament, tournsize=self.tournament_size)
        
        # Statistics
        self.stats = tools.Statistics(lambda ind: ind.fitness.values)
        self.stats.register("avg", np.mean)
        self.stats.register("std", np.std)
        self.stats.register("min", np.min)
        self.stats.register("max", np.max)
        
        # Hall of Fame (keep best individuals)
        self.hof = tools.HallOfFame(10)
    
    def _evaluate_individual(self, individual: List[int]) -> Tuple[float]:
        """
        Evaluate fitness of an individual
        
        This is where we:
        1. Convert genes to BackendConfiguration
        2. Deploy configuration to test environment
        3. Measure performance metrics
        4. Calculate fitness score
        """
        
        # Convert genes to configuration
        config = BackendConfiguration.from_genes(individual)
        
        # Get performance metrics
        if self.performance_evaluator:
            try:
                metrics = self.performance_evaluator(config)
            except Exception as e:
                logger.error("Performance evaluation failed", exc_info=e)
                # Return very low fitness on error
                return (0.0,)
        else:
            # For testing: use simulated metrics
            metrics = self._simulate_metrics(config)
        
        # Calculate fitness
        fitness = self.fitness_evaluator.calculate_fitness(config, metrics)
        
        logger.debug(
            "Individual evaluated",
            config=str(config)[:100],
            fitness=f"{fitness:.4f}"
        )
        
        return (fitness,)
    
    def _simulate_metrics(self, config: BackendConfiguration) -> PerformanceMetrics:
        """
        Simulate performance metrics for testing
        In production, this is replaced with real performance testing
        """
        
        # Simulate latency based on thread pool and DB pool
        base_latency = 100
        thread_factor = max(0.5, 1.0 - (config.thread_pool_size - 5) / 100)
        db_factor = max(0.5, 1.0 - (config.db_connection_pool_size - 10) / 200)
        
        latency = base_latency * thread_factor * db_factor
        
        # Simulate cost based on resource allocation
        daily_cost = (
            (config.thread_pool_size * 0.05) +
            (config.db_connection_pool_size * 0.02) +
            (config.cache_max_memory_mb * 0.001)
        )
        
        # Simulate throughput
        rps = min(10000, config.thread_pool_size * 50)
        
        # Simulate error rate (higher with extreme configs)
        error_rate = 0.001
        if config.thread_pool_size > 80 or config.db_connection_pool_size > 150:
            error_rate += 0.01  # More errors with extreme configs
        
        return PerformanceMetrics(
            latency_p50=latency * 0.8,
            latency_p95=latency * 1.2,
            latency_p99=latency * 1.5,
            avg_latency=latency,
            requests_per_second=rps,
            error_rate=error_rate,
            uptime=0.999,
            cpu_usage=min(0.95, config.thread_pool_size / 100),
            memory_usage=min(0.95, config.cache_max_memory_mb / 2048),
            estimated_daily_cost=daily_cost,
            test_duration_seconds=300,
            total_requests=int(rps * 300)
        )
    
    def _custom_crossover(self, ind1: List, ind2: List) -> Tuple[List, List]:
        """
        Custom crossover operator
        
        Uses uniform crossover but respects related parameters
        Example: thread_pool_size and thread_pool_max_queue_size are related
        """
        
        # Clone individuals
        child1 = creator.Individual(ind1[:])
        child2 = creator.Individual(ind2[:])
        
        # Group related genes (they should be inherited together)
        gene_groups = [
            [0, 1],  # Thread pool related
            [2, 3, 4, 5],  # Database related
            [6, 7, 8, 9],  # Cache related
            [10, 11, 12, 13]  # API related
        ]
        
        # Crossover by groups (50% chance to swap each group)
        for group in gene_groups:
            if random.random() < 0.5:
                for gene_idx in group:
                    child1[gene_idx], child2[gene_idx] = child2[gene_idx], child1[gene_idx]
        
        return child1, child2
    
    def _custom_mutate(self, individual: List) -> Tuple[List]:
        """
        Custom mutation operator with safety constraints
        
        - Don't change more than 30% from current value
        - Don't mutate more than 3 genes at once (configurable)
        - Respect gene bounds
        """
        
        # Decide how many genes to mutate (1-3)
        num_mutations = random.randint(1, 3)
        genes_to_mutate = random.sample(range(len(individual)), num_mutations)
        
        for gene_idx in genes_to_mutate:
            current_value = individual[gene_idx]
            min_val, max_val = self.gene_bounds[gene_idx]
            
            # Gaussian mutation within ±30% of current value
            max_change = current_value * 0.30
            delta = random.gauss(0, max_change / 2)
            
            new_value = int(current_value + delta)
            
            # Clamp to bounds
            new_value = max(min_val, min(max_val, new_value))
            
            individual[gene_idx] = new_value
            
            logger.debug(
                "Gene mutated",
                gene_idx=gene_idx,
                old_value=current_value,
                new_value=new_value
            )
        
        return (individual,)
    
    def evolve(self) -> Dict[str, Any]:
        """
        Run the genetic algorithm evolution
        
        Returns:
            Dict with evolution results including best configuration
        """
        
        logger.info("🧬 Starting evolution...")
        
        # Create initial population
        population = self.toolbox.population(n=self.population_size)
        
        # Evaluate initial population
        logger.info("Evaluating initial population...")
        fitnesses = map(self.toolbox.evaluate, population)
        for ind, fit in zip(population, fitnesses):
            ind.fitness.values = fit
        
        # Evolution loop
        for generation in range(self.generations):
            logger.info(f"Generation {generation + 1}/{self.generations}")
            
            # Select the next generation (with elitism)
            offspring = self.toolbox.select(population, len(population) - self.elitism_count)
            offspring = list(map(self.toolbox.clone, offspring))
            
            # Add elite individuals
            elite = tools.selBest(population, self.elitism_count)
            
            # Crossover
            for child1, child2 in zip(offspring[::2], offspring[1::2]):
                if random.random() < self.crossover_rate:
                    self.toolbox.mate(child1, child2)
                    del child1.fitness.values
                    del child2.fitness.values
            
            # Mutation
            for mutant in offspring:
                if random.random() < self.mutation_rate:
                    self.toolbox.mutate(mutant)
                    del mutant.fitness.values
            
            # Evaluate individuals with invalid fitness
            invalid_ind = [ind for ind in offspring if not ind.fitness.valid]
            fitnesses = map(self.toolbox.evaluate, invalid_ind)
            for ind, fit in zip(invalid_ind, fitnesses):
                ind.fitness.values = fit
            
            # Replace population
            population[:] = offspring + elite
            
            # Update statistics
            self.hof.update(population)
            record = self.stats.compile(population)
            self.stats_history.append(record)
            
            logger.info(
                f"Gen {generation + 1}",
                avg_fitness=f"{record['avg']:.4f}",
                max_fitness=f"{record['max']:.4f}",
                min_fitness=f"{record['min']:.4f}"
            )
            
            # Call generation callback if provided
            if self.generation_callback:
                self.generation_callback(generation + 1, record)
            
            # Check for convergence (disabled for demo to show full evolution)
            # Uncomment to enable early stopping:
            # if self._check_convergence():
            #     logger.info(f"⚡ Converged early at generation {generation + 1}")
            #     break
        
        # Get best individual
        best_ind = tools.selBest(population, 1)[0]
        best_config = BackendConfiguration.from_genes(best_ind)
        best_config.fitness_score = best_ind.fitness.values[0]
        
        self.best_individual = best_config
        
        logger.info(
            "🎉 Evolution complete!",
            best_fitness=f"{best_config.fitness_score:.4f}",
            best_config=str(best_config)
        )
        
        return {
            "best_configuration": best_config.to_dict(),
            "best_fitness": best_config.fitness_score,
            "generations_run": len(self.stats_history),
            "evolution_history": self.stats_history,
            "hall_of_fame": [
                BackendConfiguration.from_genes(ind).to_dict() 
                for ind in self.hof
            ]
        }
    
    def _check_convergence(self, window: int = 5, threshold: float = 0.01) -> bool:
        """
        Check if evolution has converged
        
        Convergence = fitness improvement < threshold for 'window' generations
        """
        
        if len(self.stats_history) < window:
            return False
        
        recent_max = [record['max'] for record in self.stats_history[-window:]]
        improvement = (recent_max[-1] - recent_max[0]) / recent_max[0] if recent_max[0] > 0 else 0
        
        return abs(improvement) < threshold

