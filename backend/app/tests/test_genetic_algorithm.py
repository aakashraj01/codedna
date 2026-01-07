"""
Unit tests for Genetic Algorithm Engine
"""

import pytest
from app.core.genetic import GeneticOptimizer, BackendConfiguration, FitnessEvaluator
from app.core.genetic.fitness import PerformanceMetrics


class TestBackendConfiguration:
    """Test BackendConfiguration (Chromosome)"""
    
    def test_random_generation(self):
        """Test random configuration generation"""
        config = BackendConfiguration.random(generation=1)
        
        assert isinstance(config, BackendConfiguration)
        assert config.generation == 1
        assert 5 <= config.thread_pool_size <= 100
        assert 10 <= config.db_connection_pool_size <= 200
        assert config.cache_strategy in ['LRU', 'LFU', 'ARC', 'FIFO']
    
    def test_to_genes_and_back(self):
        """Test gene encoding/decoding"""
        original_config = BackendConfiguration.random(generation=5)
        genes = original_config.to_genes()
        
        assert isinstance(genes, list)
        assert len(genes) == 14
        
        # Decode back
        decoded_config = BackendConfiguration.from_genes(genes, generation=5)
        
        assert decoded_config.thread_pool_size == original_config.thread_pool_size
        assert decoded_config.db_connection_pool_size == original_config.db_connection_pool_size
        assert decoded_config.cache_strategy == original_config.cache_strategy
    
    def test_to_env_vars(self):
        """Test environment variable conversion"""
        config = BackendConfiguration.random()
        env_vars = config.to_env_vars()
        
        assert 'THREAD_POOL_SIZE' in env_vars
        assert 'DB_POOL_SIZE' in env_vars
        assert 'CACHE_STRATEGY' in env_vars
        assert env_vars['CACHE_STRATEGY'] in ['LRU', 'LFU', 'ARC', 'FIFO']


class TestFitnessEvaluator:
    """Test Fitness Evaluation"""
    
    def test_fitness_calculation(self):
        """Test fitness score calculation"""
        evaluator = FitnessEvaluator()
        config = BackendConfiguration.random()
        
        metrics = PerformanceMetrics(
            latency_p50=45.0,
            latency_p95=120.0,
            latency_p99=250.0,
            avg_latency=75.0,
            requests_per_second=1000.0,
            error_rate=0.001,
            uptime=0.999,
            cpu_usage=0.5,
            memory_usage=0.6,
            estimated_daily_cost=10.0,
            test_duration_seconds=300,
            total_requests=300000
        )
        
        fitness = evaluator.calculate_fitness(config, metrics)
        
        assert 0.0 <= fitness <= 1.0
        assert isinstance(fitness, float)
    
    def test_performance_score(self):
        """Test performance scoring"""
        evaluator = FitnessEvaluator()
        
        # Excellent latency
        good_metrics = PerformanceMetrics(
            latency_p50=30.0, latency_p95=45.0, latency_p99=60.0,
            avg_latency=35.0, requests_per_second=1000.0,
            error_rate=0.001, uptime=0.999,
            cpu_usage=0.5, memory_usage=0.5,
            estimated_daily_cost=10.0,
            test_duration_seconds=300, total_requests=300000
        )
        
        good_score = evaluator._calculate_performance_score(good_metrics)
        assert good_score >= 0.8  # Should be high
        
        # Poor latency
        bad_metrics = PerformanceMetrics(
            latency_p50=500.0, latency_p95=1200.0, latency_p99=2000.0,
            avg_latency=800.0, requests_per_second=100.0,
            error_rate=0.05, uptime=0.95,
            cpu_usage=0.9, memory_usage=0.9,
            estimated_daily_cost=50.0,
            test_duration_seconds=300, total_requests=30000
        )
        
        bad_score = evaluator._calculate_performance_score(bad_metrics)
        assert bad_score < 0.5  # Should be low


class TestGeneticOptimizer:
    """Test Genetic Algorithm Engine"""
    
    def test_initialization(self):
        """Test optimizer initialization"""
        optimizer = GeneticOptimizer(
            population_size=5,
            generations=3,
            mutation_rate=0.15,
            crossover_rate=0.7
        )
        
        assert optimizer.population_size == 5
        assert optimizer.generations == 3
        assert optimizer.mutation_rate == 0.15
        assert optimizer.crossover_rate == 0.7
    
    def test_evolution(self):
        """Test evolution process (with simulated metrics)"""
        optimizer = GeneticOptimizer(
            population_size=5,
            generations=3
        )
        
        result = optimizer.evolve()
        
        assert 'best_configuration' in result
        assert 'best_fitness' in result
        assert 'generations_run' in result
        assert 'evolution_history' in result
        
        assert result['generations_run'] <= 3
        assert 0.0 <= result['best_fitness'] <= 1.0
        assert len(result['evolution_history']) == result['generations_run']
    
    def test_convergence_detection(self):
        """Test early convergence detection"""
        optimizer = GeneticOptimizer(
            population_size=5,
            generations=100  # High number, should converge early
        )
        
        result = optimizer.evolve()
        
        # Should converge before 100 generations
        assert result['generations_run'] < 100
    
    def test_custom_crossover(self):
        """Test custom crossover operator"""
        optimizer = GeneticOptimizer(population_size=5, generations=3)
        
        ind1 = [50, 1000, 100, 5000, 10000, 500, 1800, 512, 2, 85, 1000, 5000, 3, 30]
        ind2 = [30, 2000, 60, 3000, 15000, 1000, 3600, 1024, 1, 90, 2000, 10000, 2, 50]
        
        child1, child2 = optimizer._custom_crossover(ind1, ind2)
        
        assert len(child1) == 14
        assert len(child2) == 14
        # Children should have mix of parent genes
        assert child1 != ind1 or child2 != ind2
    
    def test_custom_mutation(self):
        """Test custom mutation operator"""
        optimizer = GeneticOptimizer(population_size=5, generations=3)
        
        original = [50, 1000, 100, 5000, 10000, 500, 1800, 512, 2, 85, 1000, 5000, 3, 30]
        individual = original.copy()
        
        mutated = optimizer._custom_mutate(individual)
        
        # Should mutate 1-3 genes
        differences = sum(1 for i, (a, b) in enumerate(zip(original, mutated[0])) if a != b)
        assert 1 <= differences <= 3
        
        # Mutations should respect bounds
        for i, value in enumerate(mutated[0]):
            min_val, max_val = optimizer.gene_bounds[i]
            assert min_val <= value <= max_val

