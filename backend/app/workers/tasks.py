"""
Celery tasks for background optimization
"""

from celery import Task
from datetime import datetime
import structlog
from uuid import UUID

from app.workers.celery_app import celery_app
from app.models import SessionLocal, Project, EvolutionRun, Configuration, EvolutionStatus
from app.core.genetic import GeneticOptimizer, BackendConfiguration
from app.core.metrics.prometheus_client import PrometheusMetricsCollector
from app.services.deployment import ConfigurationDeployer

logger = structlog.get_logger()


class OptimizationTask(Task):
    """Base task for optimization with proper cleanup"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        logger.error(
            "Optimization task failed",
            task_id=task_id,
            error=str(exc),
            evolution_run_id=kwargs.get("evolution_run_id")
        )
        
        # Update database
        db = SessionLocal()
        try:
            evolution_run_id = kwargs.get("evolution_run_id")
            if evolution_run_id:
                evolution_run = db.query(EvolutionRun).filter(
                    EvolutionRun.id == evolution_run_id
                ).first()
                
                if evolution_run:
                    evolution_run.status = EvolutionStatus.FAILED
                    evolution_run.error_message = str(exc)[:1000]
                    evolution_run.completed_at = datetime.utcnow()
                    db.commit()
        finally:
            db.close()


@celery_app.task(base=OptimizationTask, bind=True)
def run_optimization(self, evolution_run_id: str):
    """
    Run genetic algorithm optimization
    
    Args:
        evolution_run_id: UUID of the evolution run
    """
    logger.info("Starting optimization task", evolution_run_id=evolution_run_id)
    
    db = SessionLocal()
    
    try:
        # Get evolution run
        evolution_run = db.query(EvolutionRun).filter(
            EvolutionRun.id == UUID(evolution_run_id)
        ).first()
        
        if not evolution_run:
            raise ValueError(f"Evolution run {evolution_run_id} not found")
        
        # Update status
        evolution_run.status = EvolutionStatus.RUNNING
        evolution_run.started_at = datetime.utcnow()
        db.commit()
        
        # Get project
        project = db.query(Project).filter(
            Project.id == evolution_run.project_id
        ).first()
        
        if not project:
            raise ValueError(f"Project {evolution_run.project_id} not found")
        
        logger.info(
            "Running optimization",
            project=project.name,
            population_size=evolution_run.population_size,
            generations=evolution_run.max_generations
        )
        
        # REAL Docker deployment with metrics collection
        deployer = ConfigurationDeployer(
            target_service_name=project.target_service_name
        )
        
        # Create metrics collector with service name (used as Prometheus job name)
        metrics_collector = PrometheusMetricsCollector(
            target_service_url=project.target_service_url,
            job_name=project.target_service_name  # Pass the actual service name
        )
        
        def performance_evaluator(config: BackendConfiguration):
            """
            Evaluate configuration with REAL Docker deployment
            
            Steps:
            1. Deploy configuration to Docker container
            2. Wait for container to stabilize
            3. Collect metrics (sync version for Celery)
            """
            logger.info(
                "Evaluating configuration",
                threads=config.thread_pool_size,
                db_pool=config.db_connection_pool_size,
                cache=config.cache_strategy
            )
            
            # Deploy to Docker container
            deploy_success = deployer.deploy_configuration(config, test_mode=True)
            
            if not deploy_success:
                logger.warning("Docker deployment failed, using simulated metrics")
                # Fall back to simulation if deployment fails
                return None  # Will use built-in simulation
            
            # Import settings first
            import time
            import docker
            import threading
            import requests
            from app.core.config import settings
            
            # Get the test container's port for direct traffic
            docker_client = docker.from_env()
            container_name = f"{project.target_service_name}test"
            
            try:
                container = docker_client.containers.get(container_name)
                # Get the mapped port (e.g., 0.0.0.0:54735->8000/tcp)
                port_info = container.attrs['NetworkSettings']['Ports'].get('8000/tcp', [])
                if port_info:
                    test_port = port_info[0]['HostPort']
                    test_url = f"http://localhost:{test_port}"
                    logger.info(f"Test container exposed on {test_url}")
                else:
                    logger.error("Test container has no exposed port!")
                    test_url = None
            except Exception as e:
                logger.error(f"Failed to get test container port: {e}")
                test_url = None
            
            traffic_thread = None
            if test_url:
                # Send load test traffic to THIS specific test container
                logger.info(f"Generating load test traffic to {test_url}")
                
                # Generate continuous traffic for 30 seconds
                traffic_duration = min(30, settings.METRICS_COLLECTION_WINDOW // 2)
                
                def generate_traffic():
                    """Generate HIGH-VOLUME continuous traffic to test container"""
                    import time as time_module
                    from threading import Thread, Lock
                    from queue import Queue
                    
                    # Hit endpoints that exist and stress thread pools and DB connections
                    endpoints = [
                        '/api/products/',  # List products
                        '/api/products/1',  # Get product details
                        '/api/products/5',  # Another product
                        '/api/products/10',  # Another product
                        '/api/products/search?q=laptop',  # Search
                        '/api/products/search?q=phone',  # Search
                        '/api/orders/user/1',  # Get user orders (N+1)
                        '/api/orders/user/5',  # Get user orders
                        '/api/users/1',  # Get user
                        '/api/users/5'  # Get user
                    ]
                    
                    request_count = 0
                    count_lock = Lock()
                    should_stop = False
                    
                    def worker():
                        """Worker thread that continuously sends requests"""
                        nonlocal request_count
                        while not should_stop:
                            for endpoint in endpoints:
                                if should_stop:
                                    break
                                try:
                                    # Increased timeout to 5s for complex endpoints
                                    requests.get(f"{test_url}{endpoint}", timeout=5)
                                    with count_lock:
                                        request_count += 1
                                except Exception as e:
                                    # Silently fail but don't crash
                                    pass
                    
                    # Start 20 worker threads for realistic concurrent load
                    # This creates meaningful stress without overwhelming test containers
                    # 20 threads × 10 endpoints = 200 concurrent requests (realistic load)
                    workers = [Thread(target=worker, daemon=True) for _ in range(20)]
                    for w in workers:
                        w.start()
                    
                    # Let them run for the duration
                    time_module.sleep(traffic_duration)
                    should_stop = True
                    
                    # Wait for workers to finish (max 2 seconds)
                    for w in workers:
                        w.join(timeout=0.2)
                    
                    logger.info(f"Traffic generation completed: {request_count} requests sent")
                
                # Give container 3 seconds to warm up before hammering it
                logger.info("Waiting 3s for container to initialize...")
                time.sleep(3)
                
                # Generate traffic in background thread
                traffic_thread = threading.Thread(target=generate_traffic)
                traffic_thread.start()
                
                logger.info(f"Traffic generation running for {traffic_duration}s...")
            
            # Wait for traffic generation to complete
            wait_time = min(30, settings.METRICS_COLLECTION_WINDOW // 2)
            time.sleep(wait_time + 5)  # Extra 5 seconds for Prometheus to scrape
            
            # Ensure traffic thread completed
            if test_url and traffic_thread and traffic_thread.is_alive():
                logger.info("Waiting for traffic generation to complete...")
                traffic_thread.join(timeout=10)
            
            # Create metrics collector for the test container
            # Query metrics from the test job in Prometheus
            test_metrics_collector = PrometheusMetricsCollector(
                target_service_url=test_url if test_url else project.target_service_url,
                job_name="ecommerce-api-test"  # Prometheus job for test containers
            )
            
            # Collect metrics (synchronous version)
            try:
                metrics = test_metrics_collector.collect_metrics_sync(
                    duration=settings.METRICS_COLLECTION_WINDOW
                )
                logger.info(
                    "Metrics collected from Prometheus",
                    latency_p95=f"{metrics.latency_p95:.2f}ms",
                    rps=f"{metrics.requests_per_second:.1f}",
                    error_rate=f"{metrics.error_rate:.4f}"
                )
                return metrics
            except Exception as e:
                logger.error("Metrics collection failed", error=str(e))
                # Fall back to simulation
                return None
        
        # Create genetic optimizer with REAL performance evaluator
        optimizer = GeneticOptimizer(
            population_size=evolution_run.population_size,
            generations=evolution_run.max_generations,
            mutation_rate=float(evolution_run.mutation_rate),
            crossover_rate=float(evolution_run.crossover_rate),
            performance_evaluator=performance_evaluator  # REAL Docker + metrics!
        )
        
        # Custom callback to update progress
        def generation_callback(generation: int, stats: dict):
            """Called after each generation - updates database in real-time"""
            evolution_run.current_generation = generation
            evolution_run.best_fitness_score = stats.get("max")
            
            # Save generation stats to evolution_history
            # Important: Make a copy of the list to trigger SQLAlchemy change detection
            current_history = evolution_run.evolution_history or []
            current_history.append({
                "generation": generation,
                "avg": float(stats.get("avg", 0)),
                "max": float(stats.get("max", 0)),
                "min": float(stats.get("min", 0)),
                "std": float(stats.get("std", 0))
            })
            
            # Reassign to trigger SQLAlchemy update
            evolution_run.evolution_history = current_history
            
            # Mark the field as modified explicitly
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(evolution_run, "evolution_history")
            
            # Commit to database
            db.commit()
            db.refresh(evolution_run)
            
            logger.info(
                f"Generation {generation}",
                avg_fitness=f"{stats.get('avg'):.4f}",
                max_fitness=f"{stats.get('max'):.4f}"
            )
        
        # Add callback to optimizer
        optimizer.generation_callback = generation_callback
        
        # Run evolution
        result = optimizer.evolve()
        
        # Save best configuration
        best_config_dict = result["best_configuration"]
        best_config = Configuration(
            project_id=project.id,
            evolution_run_id=evolution_run.id,
            genes=best_config_dict,
            fitness_score=result["best_fitness"],
            generation=result["generations_run"],
            is_deployed="pending"
        )
        
        db.add(best_config)
        db.flush()
        
        # Update evolution run
        evolution_run.best_configuration_id = best_config.id
        evolution_run.status = EvolutionStatus.COMPLETED
        evolution_run.completed_at = datetime.utcnow()
        
        # Update project
        if not project.best_configuration_id or best_config.fitness_score > (
            db.query(Configuration).filter(
                Configuration.id == project.best_configuration_id
            ).first().fitness_score or 0
        ):
            project.best_configuration_id = best_config.id
        
        db.commit()
        
        logger.info(
            "Optimization completed",
            evolution_run_id=evolution_run_id,
            best_fitness=result["best_fitness"],
            generations=result["generations_run"]
        )
        
        return {
            "evolution_run_id": str(evolution_run.id),
            "best_fitness": result["best_fitness"],
            "generations_run": result["generations_run"],
            "best_configuration_id": str(best_config.id)
        }
        
    except Exception as e:
        logger.error("Optimization failed", error=str(e), exc_info=e)
        
        if evolution_run:
            evolution_run.status = EvolutionStatus.FAILED
            evolution_run.error_message = str(e)[:1000]
            evolution_run.completed_at = datetime.utcnow()
            db.commit()
        
        raise
        
    finally:
        db.close()


@celery_app.task
def deploy_configuration(configuration_id: str):
    """
    Deploy a configuration to production
    
    Args:
        configuration_id: UUID of the configuration to deploy
    """
    logger.info("Deploying configuration", configuration_id=configuration_id)
    
    db = SessionLocal()
    
    try:
        # Get configuration
        config = db.query(Configuration).filter(
            Configuration.id == UUID(configuration_id)
        ).first()
        
        if not config:
            raise ValueError(f"Configuration {configuration_id} not found")
        
        # Get project
        project = db.query(Project).filter(
            Project.id == config.project_id
        ).first()
        
        # Convert to BackendConfiguration
        backend_config = BackendConfiguration(**config.genes)
        
        # Deploy
        deployer = ConfigurationDeployer(
            target_service_name=project.target_service_name
        )
        
        deployer.deploy_configuration(backend_config, test_mode=False)
        
        # Update configuration
        config.is_deployed = "deployed"
        config.deployed_at = datetime.utcnow()
        
        # Update project current configuration
        project.current_configuration_id = config.id
        
        db.commit()
        
        logger.info("Configuration deployed successfully", configuration_id=configuration_id)
        
        return {
            "configuration_id": str(config.id),
            "status": "deployed"
        }
        
    except Exception as e:
        logger.error("Deployment failed", error=str(e), exc_info=e)
        
        if config:
            config.is_deployed = "failed"
            db.commit()
        
        raise
        
    finally:
        db.close()

