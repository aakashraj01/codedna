"""
Configuration Deployment Service
Deploys backend configurations to target services
"""

import docker
from typing import Optional
import structlog
import time

from app.core.genetic.chromosome import BackendConfiguration

logger = structlog.get_logger()


class ConfigurationDeployer:
    """
    Deploys backend configurations to Docker containers
    """
    
    def __init__(self, target_service_name: str):
        self.target_service_name = target_service_name
        self.docker_client = docker.from_env()
    
    def deploy_configuration(
        self, 
        config: BackendConfiguration, 
        test_mode: bool = True
    ) -> bool:
        """
        Deploy a configuration to the target service
        
        Args:
            config: Backend configuration to deploy
            test_mode: If True, deploy to test container; if False, deploy to production
            
        Returns:
            True if deployment succeeded
        """
        
        container_name = f"{self.target_service_name}{'test' if test_mode else ''}"
        
        logger.info(
            "Deploying configuration",
            container=container_name,
            test_mode=test_mode,
            config=str(config)[:100]
        )
        
        try:
            # Get environment variables from configuration
            env_vars = config.to_env_vars()
            
            # Try to get existing container
            try:
                container = self.docker_client.containers.get(container_name)
                logger.info(f"Found existing container: {container_name}")
                
                # Update environment and restart
                container.stop()
                container.remove()
                
            except docker.errors.NotFound:
                logger.info(f"Container {container_name} not found, will create new one")
            
            # Get the image from the main service
            try:
                main_container = self.docker_client.containers.get(self.target_service_name)
                image = main_container.image
            except docker.errors.NotFound:
                logger.warning(f"Main container {self.target_service_name} not found")
                # Use default image for e-commerce API
                image = "codedna-ecommerce-api:latest"
            
            # Create new container with updated configuration
            container = self.docker_client.containers.run(
                image=image.tags[0] if hasattr(image, 'tags') and image.tags else str(image),
                name=container_name,
                environment=env_vars,
                detach=True,
                network="docker_codedna-network",  # Use the docker-compose network
                ports={'8000/tcp': None} if test_mode else None,  # Random port for test
                labels={"codedna.managed": "true", "codedna.test": str(test_mode)}
            )
            
            logger.info(f"Container {container_name} started with ID: {container.id[:12]}")
            
            # Wait for container to be healthy
            healthy = self._wait_for_healthy(container, timeout=60)
            
            if healthy:
                logger.info(f"✅ Configuration deployed successfully to {container_name}")
                return True
            else:
                logger.warning(f"⚠️  Container {container_name} started but health check failed")
                return False
                
        except Exception as e:
            logger.error(
                "Deployment failed",
                error=str(e),
                container=container_name,
                exc_info=e
            )
            return False
    
    def _wait_for_healthy(self, container, timeout: int = 60) -> bool:
        """
        Wait for container to become healthy
        
        Args:
            container: Docker container object
            timeout: Maximum seconds to wait
            
        Returns:
            True if container is healthy
        """
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                container.reload()
                
                # Check if container is running
                if container.status != "running":
                    logger.warning(f"Container status: {container.status}")
                    time.sleep(2)
                    continue
                
                # Check health if health check is configured
                health = container.attrs.get("State", {}).get("Health", {})
                if health:
                    status = health.get("Status")
                    if status == "healthy":
                        return True
                    elif status == "unhealthy":
                        return False
                else:
                    # No health check configured, just check if running
                    return container.status == "running"
                
            except Exception as e:
                logger.warning(f"Health check error: {e}")
            
            time.sleep(2)
        
        logger.warning(f"Health check timeout after {timeout}s")
        return False
    
    def rollback(self, test_mode: bool = True) -> bool:
        """
        Rollback to previous configuration by removing test container
        
        Args:
            test_mode: If True, rollback test container
            
        Returns:
            True if rollback succeeded
        """
        
        container_name = f"{self.target_service_name}{'test' if test_mode else ''}"
        
        logger.info("Rolling back configuration", container=container_name)
        
        try:
            container = self.docker_client.containers.get(container_name)
            container.stop()
            container.remove()
            
            logger.info(f"✅ Rollback completed for {container_name}")
            return True
            
        except docker.errors.NotFound:
            logger.warning(f"Container {container_name} not found for rollback")
            return False
            
        except Exception as e:
            logger.error(f"Rollback failed: {e}", exc_info=e)
            return False

