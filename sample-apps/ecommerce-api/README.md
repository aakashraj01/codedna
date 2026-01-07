# 🛍️ E-Commerce Sample API

This is a sample e-commerce API that serves as the **optimization target** for CodeDNA.

## Purpose

This API demonstrates realistic backend performance characteristics:
- Database queries with varying latency
- Cache hit/miss scenarios  
- N+1 query problems (intentionally inefficient)
- Write-heavy operations (order creation)
- Search functionality

CodeDNA will optimize this API's configuration to improve performance and reduce costs.

## Endpoints

### Products
- `GET /api/products` - List products (paginated)
- `GET /api/products/{id}` - Get product details
- `GET /api/products/search?q=query` - Search products
- `GET /api/products/category/{category}` - Get products by category

### Orders
- `POST /api/orders` - Create new order
- `GET /api/orders/{id}` - Get order details
- `GET /api/orders/user/{user_id}` - Get user's orders (N+1 problem)

### Users
- `GET /api/users` - List users
- `GET /api/users/{id}` - Get user details

## Configuration Parameters (Optimized by CodeDNA)

These environment variables control the API's behavior:
- `THREAD_POOL_SIZE` - Number of worker threads
- `DB_POOL_SIZE` - Database connection pool size
- `CACHE_TTL` - Cache time-to-live in seconds
- `CACHE_STRATEGY` - Cache eviction strategy (LRU/LFU/ARC/FIFO)

## Running Locally

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
```

Access at: http://localhost:8000

