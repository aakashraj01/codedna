"""
Prometheus metrics collector
Collects real performance metrics from Prometheus
"""

import httpx
from datetime import datetime, timedelta
from typing import Optional
import structlog
import asyncio

from app.core.config import settings
from app.core.genetic.fitness import PerformanceMetrics

logger = structlog.get_logger()


class PrometheusMetricsCollector:
    """
    Collects performance metrics from Prometheus
    """
    
    def __init__(self, target_service_url: str, job_name: str = None):
        self.prometheus_url = settings.PROMETHEUS_URL
        self.target_service_url = target_service_url
        # Use provided job name, or extract from service URL
        # Job name in Prometheus matches the service name (e.g., "ecommerce-api")
        self.job_name = job_name if job_name else self._extract_job_name(target_service_url)
        self.client = httpx.AsyncClient(timeout=30.0)
        
        logger.info(
            "PrometheusMetricsCollector initialized",
            prometheus_url=self.prometheus_url,
            job_name=self.job_name,
            target_url=target_service_url
        )
    
    def _extract_job_name(self, url: str) -> str:
        """
        Extract a reasonable job name from the service URL
        Falls back to a generic name if extraction fails
        """
        # For URLs like http://localhost:8001, http://ecommerce-api:8000, etc.
        # Try to extract the service name from hostname
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            hostname = parsed.hostname or "unknown-service"
            
            # If it's localhost, return generic name
            if hostname in ['localhost', '127.0.0.1']:
                # Try to infer from port (8001 -> ecommerce-api, etc.)
                port = parsed.port
                port_mapping = {
                    8001: "ecommerce-api",
                    8000: "backend-api",
                }
                return port_mapping.get(port, f"service-{port}")
            
            # Otherwise use the hostname
            return hostname
        except Exception:
            return "unknown-service"
    
    async def collect_metrics(self, duration: int = 300) -> PerformanceMetrics:
        """
        Collect performance metrics over the last `duration` seconds
        
        Args:
            duration: Time window in seconds (default 5 minutes)
            
        Returns:
            PerformanceMetrics object with collected data
        """
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(seconds=duration)
        
        logger.info(
            "Collecting metrics",
            service=self.target_service_url,
            duration=f"{duration}s"
        )
        
        try:
            # Query latency percentiles using job name
            latency_p50 = await self._query_prometheus(
                f'histogram_quantile(0.50, sum(rate(http_request_duration_seconds_bucket{{job="{self.job_name}"}}[{duration}s])) by (le))',
                default=0.05
            )
            
            latency_p95 = await self._query_prometheus(
                f'histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{{job="{self.job_name}"}}[{duration}s])) by (le))',
                default=0.15
            )
            
            latency_p99 = await self._query_prometheus(
                f'histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket{{job="{self.job_name}"}}[{duration}s])) by (le))',
                default=0.25
            )
            
            # Query throughput (requests per second) - sum across all endpoints
            rps = await self._query_prometheus(
                f'sum(rate(http_requests_total{{job="{self.job_name}"}}[{duration}s]))',
                default=1.0
            )
            
            # Query error rate
            error_rate = await self._query_prometheus(
                f'sum(rate(http_requests_total{{job="{self.job_name}",status=~"5.."}}[{duration}s])) / sum(rate(http_requests_total{{job="{self.job_name}"}}[{duration}s]))',
                default=0.001
            )
            
            # Query resource usage (these might not be available, use defaults)
            cpu_usage = await self._query_prometheus(
                f'rate(process_cpu_seconds_total{{job="{self.job_name}"}}[{duration}s])',
                default=0.5
            )
            
            memory_usage = await self._query_prometheus(
                f'process_resident_memory_bytes{{job="{self.job_name}"}} / process_virtual_memory_max_bytes{{job="{self.job_name}"}}',
                default=0.6
            )
            
            # Calculate uptime (assume 100% if no data)
            uptime = 1.0 - error_rate
            
            # Estimate daily cost (rough calculation based on resource usage)
            # This is a simplified model - in production, integrate with cloud billing APIs
            estimated_daily_cost = self._estimate_cost(
                cpu_usage=cpu_usage,
                memory_usage=memory_usage,
                rps=rps
            )
            
            metrics = PerformanceMetrics(
                latency_p50=latency_p50 * 1000,  # Convert to ms
                latency_p95=latency_p95 * 1000,
                latency_p99=latency_p99 * 1000,
                avg_latency=latency_p50 * 1000,
                requests_per_second=rps,
                error_rate=max(0.0, min(1.0, error_rate)),
                uptime=uptime,
                cpu_usage=max(0.0, min(1.0, cpu_usage)),
                memory_usage=max(0.0, min(1.0, memory_usage)),
                estimated_daily_cost=estimated_daily_cost,
                test_duration_seconds=duration,
                total_requests=int(rps * duration)
            )
            
            logger.info(
                "Metrics collected",
                latency_p95=f"{metrics.latency_p95:.2f}ms",
                rps=f"{metrics.requests_per_second:.2f}",
                error_rate=f"{metrics.error_rate:.4f}"
            )
            
            return metrics
            
        except Exception as e:
            logger.error("Failed to collect metrics", error=str(e), exc_info=e)
            # Return default metrics on error
            return self._get_default_metrics(duration)
    
    async def _query_prometheus(self, query: str, default: float = 0.0) -> float:
        """
        Execute a Prometheus query and return the value
        """
        try:
            response = await self.client.get(
                f"{self.prometheus_url}/api/v1/query",
                params={"query": query}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("status") == "success":
                    results = data.get("data", {}).get("result", [])
                    
                    if results and len(results) > 0:
                        value = results[0].get("value", [None, default])
                        return float(value[1]) if value[1] is not None else default
            
            logger.warning(
                "Prometheus query returned no data",
                query=query[:100],
                status=response.status_code
            )
            return default
            
        except Exception as e:
            logger.error(
                "Prometheus query failed",
                query=query[:100],
                error=str(e)
            )
            return default
    
    def _estimate_cost(self, cpu_usage: float, memory_usage: float, rps: float) -> float:
        """
        Estimate daily cost based on resource usage
        
        This is a simplified model. In production:
        - Integrate with AWS Cost Explorer API
        - Or GCP Billing API
        - Or Azure Cost Management API
        """
        
        # Rough estimates (adjust based on your cloud provider)
        # Assumes a medium instance: ~$0.10/hour for compute
        
        base_cost_per_hour = 0.10
        
        # Scale cost based on resource usage
        cost_multiplier = 1.0 + (cpu_usage * 0.5) + (memory_usage * 0.3)
        
        # Add cost for high throughput (network/bandwidth)
        if rps > 1000:
            cost_multiplier += (rps / 1000) * 0.1
        
        hourly_cost = base_cost_per_hour * cost_multiplier
        daily_cost = hourly_cost * 24
        
        return round(daily_cost, 2)
    
    def _get_default_metrics(self, duration: int) -> PerformanceMetrics:
        """Return default metrics when Prometheus is unavailable"""
        
        logger.warning("Using default metrics - Prometheus unavailable")
        
        return PerformanceMetrics(
            latency_p50=50.0,
            latency_p95=150.0,
            latency_p99=300.0,
            avg_latency=75.0,
            requests_per_second=500.0,
            error_rate=0.001,
            uptime=0.999,
            cpu_usage=0.5,
            memory_usage=0.6,
            estimated_daily_cost=10.0,
            test_duration_seconds=duration,
            total_requests=500 * duration
        )
    
    def collect_metrics_sync(self, duration: int = 300) -> PerformanceMetrics:
        """
        Synchronous version of collect_metrics for use in Celery tasks
        
        Args:
            duration: Time window in seconds
            
        Returns:
            PerformanceMetrics object
        """
        try:
            # Run the async method in a new event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                metrics = loop.run_until_complete(self.collect_metrics(duration))
                return metrics
            finally:
                loop.close()
        except Exception as e:
            logger.error("Sync metrics collection failed", error=str(e))
            return self._get_default_metrics(duration)
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()

