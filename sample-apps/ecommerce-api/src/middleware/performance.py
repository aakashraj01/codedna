"""
Performance Monitoring Middleware
Tracks request metrics for optimization
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import time


class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """Monitor request performance"""
    
    async def dispatch(self, request: Request, call_next):
        # Record start time
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Add custom headers
        response.headers["X-Process-Time"] = str(duration)
        
        return response

