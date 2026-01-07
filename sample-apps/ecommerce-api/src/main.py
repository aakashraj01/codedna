"""
E-Commerce Sample API
This is the TARGET application that CodeDNA will optimize
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app, Counter, Histogram, Gauge
import time
import os

from .api import products, orders, users, cart
from .middleware.performance import PerformanceMonitoringMiddleware

# Configuration from environment (these will be optimized by CodeDNA)
THREAD_POOL_SIZE = int(os.getenv("THREAD_POOL_SIZE", "10"))
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "20"))
CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))
CACHE_STRATEGY = os.getenv("CACHE_STRATEGY", "LRU")

app = FastAPI(
    title="E-Commerce API",
    description="Sample E-commerce API for CodeDNA optimization",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics - MUST be defined BEFORE mounting
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)  # Reduced buckets for faster export
)

ACTIVE_REQUESTS = Gauge(
    'http_requests_active',
    'Number of active HTTP requests'
)

# Add metrics middleware BEFORE other middleware
@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    """Track request metrics for Prometheus"""
    import re
    
    method = request.method
    path = request.url.path
    
    # Skip metrics endpoint to avoid recursion
    if path.startswith("/metrics"):
        return await call_next(request)
    
    # Normalize path to avoid cardinality explosion
    # Replace numeric IDs with {id} placeholder
    normalized_path = re.sub(r'/\d+(?=/|$)', '/{id}', path)
    
    # Increment active requests
    ACTIVE_REQUESTS.inc()
    
    # Time the request
    start_time = time.time()
    
    response = None
    try:
        response = await call_next(request)
        
        # Record duration
        duration = time.time() - start_time
        REQUEST_DURATION.labels(method=method, endpoint=normalized_path).observe(duration)
        
        # Count request
        REQUEST_COUNT.labels(
            method=method,
            endpoint=normalized_path,
            status=response.status_code
        ).inc()
        
    except Exception as e:
        # Record error
        duration = time.time() - start_time
        REQUEST_DURATION.labels(method=method, endpoint=normalized_path).observe(duration)
        REQUEST_COUNT.labels(method=method, endpoint=normalized_path, status=500).inc()
        raise
    finally:
        # Decrement active requests
        ACTIVE_REQUESTS.dec()
    
    return response

# Performance monitoring middleware
app.add_middleware(PerformanceMonitoringMiddleware)

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Include routers
app.include_router(products.router, prefix="/api/products", tags=["Products"])
app.include_router(orders.router, prefix="/api/orders", tags=["Orders"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(cart.router, prefix="/api/cart", tags=["Cart"])


@app.on_event("startup")
async def startup():
    print(f"🛍️  E-Commerce API Starting...")
    print(f"📊 Current Configuration:")
    print(f"   - Thread Pool Size: {THREAD_POOL_SIZE}")
    print(f"   - DB Pool Size: {DB_POOL_SIZE}")
    print(f"   - Cache TTL: {CACHE_TTL}s")
    print(f"   - Cache Strategy: {CACHE_STRATEGY}")
    print(f"✅ E-Commerce API Started!")


@app.get("/")
async def root():
    return {
        "service": "E-Commerce API",
        "version": "1.0.0",
        "status": "running",
        "config": {
            "thread_pool_size": THREAD_POOL_SIZE,
            "db_pool_size": DB_POOL_SIZE,
            "cache_ttl": CACHE_TTL,
            "cache_strategy": CACHE_STRATEGY
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}

