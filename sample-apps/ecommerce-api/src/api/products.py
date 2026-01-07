"""
Products API endpoints
Simulates e-commerce product operations with realistic performance characteristics
🔥 Enhanced with Big Billion Day complexity for realistic optimization testing
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
import time
import random
import math

# Try to import numpy for ML simulation, fallback if not available
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

router = APIRouter()

# Simulated database (in-memory for demo)
PRODUCTS_DB = [
    {"id": i, "name": f"Product {i}", "price": round(random.uniform(10, 1000), 2), "stock": random.randint(0, 100)}
    for i in range(1, 1001)  # 1000 products
]


@router.get("/")
async def list_products(skip: int = 0, limit: int = 20):
    """
    List products with pagination
    🔥 BIG BILLION DAY COMPLEXITY:
    - Heavy database query with sorting and filtering
    - Stock availability check (simulates JOIN across inventory table)
    - Price calculation with discounts (CPU intensive)
    - Recommendation engine (simulates ML inference)
    """
    # Simulate complex database query with JOINs (products + inventory + pricing)
    # This is where DB pool size REALLY matters!
    db_query_time = random.uniform(0.05, 0.15)  # Heavier query
    time.sleep(db_query_time)
    
    # Get products
    products = PRODUCTS_DB[skip : skip + limit]
    
    # Simulate stock availability check (JOIN with inventory table)
    # Each product requires an additional DB query - pressure on connection pool!
    for product in products:
        time.sleep(random.uniform(0.002, 0.008))  # Simulates connection pool wait
        
        # Calculate discounts (CPU intensive - benefits from more threads)
        base_price = product["price"]
        discount = (base_price * 0.1 * random.random())  # 0-10% random discount
        product["discounted_price"] = round(base_price - discount, 2)
        product["savings"] = round(discount, 2)
        
        # Simulate recommendation score calculation (CPU work)
        import math
        popularity_score = sum([math.sqrt(i) for i in range(1, 100)]) / 100
        product["popularity"] = round(popularity_score * random.random(), 2)
    
    return {
        "products": products,
        "total": len(PRODUCTS_DB),
        "skip": skip,
        "limit": limit
    }


@router.get("/search")
async def search_products(q: str = "", limit: int = 20):
    """
    Search products
    🔥 BIG BILLION DAY COMPLEXITY:
    - Full-text search across multiple fields
    - Fuzzy matching algorithm (CPU intensive)
    - Relevance scoring with ML
    - Results sorting and ranking
    """
    # Simulate complex full-text search (heavy CPU + DB)
    search_latency = random.uniform(0.1, 0.4)  # Much heavier!
    time.sleep(search_latency)
    
    # Simple search simulation
    results = [p for p in PRODUCTS_DB if q.lower() in p["name"].lower()][:limit * 2]
    
    # Simulate relevance scoring (CPU intensive - benefits from thread pool!)
    import math
    for product in results:
        # Complex scoring algorithm
        relevance = sum([
            math.log(i + 1) * random.random() 
            for i in range(50)
        ]) / 50
        product["relevance_score"] = round(relevance, 3)
        
        # Simulate checking if product is in user's wishlist (DB query)
        time.sleep(random.uniform(0.001, 0.005))
    
    # Sort by relevance (CPU work)
    results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
    
    return {
        "query": q,
        "results": results[:limit],
        "count": len(results[:limit])
    }


@router.get("/{product_id}")
async def get_product(product_id: int):
    """
    Get a single product
    🔥 BIG BILLION DAY COMPLEXITY:
    - Cache lookup with TTL management
    - Related products query (simulates complex JOIN)
    - Price history aggregation
    - User review statistics
    - External inventory service call
    """
    # Simulate cache lookup
    cache_hit = random.random() < 0.7  # 70% cache hit rate
    
    if cache_hit:
        # Cache hit - fast response
        time.sleep(random.uniform(0.001, 0.005))
    else:
        # Cache miss - complex database query with multiple JOINs
        time.sleep(random.uniform(0.05, 0.15))
    
    product = next((p for p in PRODUCTS_DB if p["id"] == product_id), None)
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Enrich product data with additional queries (puts pressure on DB pool!)
    
    # 1. Get related products (simulates JOIN on product_tags table)
    time.sleep(random.uniform(0.01, 0.03))
    related = random.sample(PRODUCTS_DB, min(5, len(PRODUCTS_DB)))
    product["related_products"] = [{"id": p["id"], "name": p["name"]} for p in related]
    
    # 2. Get price history (simulates aggregation query)
    time.sleep(random.uniform(0.02, 0.05))
    import math
    product["price_history"] = {
        "avg_30_days": round(product["price"] * (1 + random.uniform(-0.1, 0.1)), 2),
        "min_price": round(product["price"] * 0.9, 2),
        "max_price": round(product["price"] * 1.1, 2)
    }
    
    # 3. Get review statistics (simulates complex aggregation)
    time.sleep(random.uniform(0.015, 0.04))
    product["reviews"] = {
        "average_rating": round(random.uniform(3.5, 5.0), 1),
        "total_reviews": random.randint(10, 5000),
        "distribution": {
            "5_star": random.randint(40, 60),
            "4_star": random.randint(20, 30),
            "3_star": random.randint(5, 15),
            "2_star": random.randint(2, 8),
            "1_star": random.randint(0, 5)
        }
    }
    
    # 4. Check real-time inventory (simulates external service call)
    # This adds latency - more threads = more concurrent external calls = faster
    time.sleep(random.uniform(0.03, 0.1))
    product["inventory_status"] = {
        "available": random.choice([True, False]),
        "warehouse_count": random.randint(1, 10),
        "estimated_delivery": f"{random.randint(1, 7)} days"
    }
    
    return product


@router.get("/trending")
async def get_trending_products(limit: int = 20):
    """
    Get trending products - Big Billion Day HOT endpoint!
    This endpoint gets HAMMERED during sales.
    - Real-time trending calculation
    - Multiple aggregations
    - Social proof queries
    """
    # Heavy aggregation query across orders, views, and sales
    time.sleep(random.uniform(0.06, 0.18))
    
    trending = random.sample(PRODUCTS_DB, min(limit, len(PRODUCTS_DB)))
    
    for product in trending:
        # Calculate trending score (CPU intensive)
        views_24h = random.randint(100, 10000)
        sales_24h = random.randint(10, 500)
        
        import math
        trending_score = math.log(views_24h + 1) * 0.3 + math.log(sales_24h + 1) * 0.7
        product["trending_score"] = round(trending_score, 2)
        product["views_24h"] = views_24h
        product["sales_24h"] = sales_24h
        
        # Each product requires stock check (DB query)
        time.sleep(random.uniform(0.005, 0.015))
    
    return {"trending": trending, "updated_at": datetime.utcnow().isoformat()}


@router.get("/deals")
async def get_flash_deals(limit: int = 15):
    """
    Get flash deals - Another HOT endpoint during Big Billion Day
    - Time-limited offers
    - Stock countdown
    - Price comparisons
    """
    # Query active deals (complex query with time filters)
    time.sleep(random.uniform(0.04, 0.12))
    
    deals = random.sample(PRODUCTS_DB, min(limit, len(PRODUCTS_DB)))
    
    for deal in deals:
        # Calculate discount percentage (CPU work)
        original_price = deal["price"] * random.uniform(1.2, 1.8)
        discount_pct = ((original_price - deal["price"]) / original_price) * 100
        
        deal["original_price"] = round(original_price, 2)
        deal["discount_percentage"] = round(discount_pct, 1)
        deal["time_left_seconds"] = random.randint(60, 3600)
        deal["units_sold"] = random.randint(0, 500)
        deal["units_remaining"] = random.randint(0, 50)
        
        # Check if user is eligible for extra discount (DB query)
        time.sleep(random.uniform(0.003, 0.01))
    
    return {"deals": deals, "total": len(deals)}


@router.get("/bestsellers")
async def get_bestsellers(category: Optional[str] = None, limit: int = 20):
    """
    Get bestselling products
    - Complex aggregation across sales data
    - Category filtering
    - Real-time ranking
    """
    # Heavy aggregation query
    time.sleep(random.uniform(0.08, 0.2))
    
    bestsellers = random.sample(PRODUCTS_DB, min(limit, len(PRODUCTS_DB)))
    
    for product in bestsellers:
        # Calculate sales rank (aggregation query)
        time.sleep(random.uniform(0.01, 0.03))
        product["sales_rank"] = random.randint(1, 1000)
        product["units_sold_month"] = random.randint(100, 5000)
        
        # Get competitor pricing (external API call simulation)
        time.sleep(random.uniform(0.02, 0.06))
        product["competitor_price"] = round(product["price"] * random.uniform(0.9, 1.15), 2)
    
    return {"bestsellers": bestsellers, "category": category}


from datetime import datetime

@router.get("/category/{category}")
async def get_products_by_category(category: str, skip: int = 0, limit: int = 20):
    """
    Get products by category
    🔥 BIG BILLION DAY COMPLEXITY:
    - Multiple table JOINs (products + categories + brands + offers)
    - Aggregate queries (AVG price, COUNT reviews)
    - Personalized sorting based on user preferences
    - Flash sale price calculation
    """
    # Simulate complex JOIN query (products JOIN categories JOIN brands)
    time.sleep(random.uniform(0.04, 0.12))
    
    # Get products
    products = random.sample(PRODUCTS_DB, min(limit * 2, len(PRODUCTS_DB)))
    
    # For each product, run additional aggregation queries
    for product in products[:limit]:
        # Get category-level statistics (aggregation query)
        time.sleep(random.uniform(0.005, 0.015))
        
        # Calculate flash sale discount (CPU intensive)
        import math
        discount_factor = sum([math.sin(i) for i in range(30)]) / 30
        product["flash_discount"] = abs(round(discount_factor * 20, 2))
        
        # Get brand popularity score (another JOIN + aggregation)
        time.sleep(random.uniform(0.003, 0.01))
        product["brand_score"] = round(random.uniform(0.5, 1.0), 2)
    
    # Sort products by complex scoring algorithm (CPU work)
    import math
    for p in products[:limit]:
        score = (
            p.get("brand_score", 0.5) * 0.3 +
            (p["stock"] / 100) * 0.2 +
            math.log(p.get("flash_discount", 1) + 1) * 0.5
        )
        p["final_score"] = round(score, 3)
    
    products = sorted(products[:limit], key=lambda x: x.get("final_score", 0), reverse=True)
    
    return {
        "category": category,
        "products": products,
        "total": len(products)
    }


@router.get("/recommendations/{user_id}")
async def get_recommendations(user_id: int, limit: int = 10):
    """
    Get personalized product recommendations
    🔥 BIG BILLION DAY COMPLEXITY - THE MOST EXPENSIVE ENDPOINT:
    - User purchase history query (multiple JOINs)
    - Collaborative filtering (simulates ML model)
    - Matrix factorization (CPU intensive!)
    - Real-time inventory check for each recommendation
    - Price optimization algorithm
    
    This endpoint benefits MASSIVELY from:
    - Higher thread count (parallel ML computations)
    - Larger DB pool (multiple concurrent queries)
    - Better cache strategy (user profiles cached)
    """
    # Step 1: Get user purchase history (complex query with JOINs)
    time.sleep(random.uniform(0.05, 0.15))
    user_history = random.sample(range(1, 1001), min(20, random.randint(5, 30)))
    
    # Step 2: Collaborative filtering - find similar users (CPU intensive!)
    if HAS_NUMPY:
        # Simulate matrix operations for recommendation engine
        user_vector = np.random.rand(50)  # User preference vector
        all_products = np.random.rand(limit * 10, 50)  # Product feature matrix
        
        # Calculate similarity scores (CPU intensive matrix multiplication)
        similarities = []
        for product_features in all_products:
            # Cosine similarity calculation
            dot_product = sum(user_vector[i] * product_features[i] for i in range(50))
            user_norm = math.sqrt(sum(x**2 for x in user_vector))
            product_norm = math.sqrt(sum(x**2 for x in product_features))
            similarity = dot_product / (user_norm * product_norm + 0.0001)
            similarities.append(similarity)
    else:
        # Fallback without numpy
        similarities = [random.random() for _ in range(limit * 10)]
    
    # CPU work - benefits from more threads!
    time.sleep(random.uniform(0.08, 0.2))
    
    # Step 3: Get top recommended products with details
    recommended = random.sample(PRODUCTS_DB, min(limit, len(PRODUCTS_DB)))
    
    # Step 4: For EACH recommendation, check multiple things (DB pool pressure!)
    for product in recommended:
        # Check current stock (DB query)
        time.sleep(random.uniform(0.01, 0.025))
        
        # Get real-time price (another DB query)
        time.sleep(random.uniform(0.008, 0.02))
        
        # Check if user's friends bought this (social proof - complex query)
        time.sleep(random.uniform(0.015, 0.04))
        
        # Get trending score (aggregation query across last 24h)
        time.sleep(random.uniform(0.01, 0.03))
        
        # External service: Check if eligible for special offers
        time.sleep(random.uniform(0.03, 0.08))
        
        product["recommendation_score"] = round(random.uniform(0.7, 1.0), 3)
        product["trending"] = random.choice([True, False])
        product["friends_bought"] = random.randint(0, 15)
    
    # Step 5: Log recommendation event (DB write)
    time.sleep(random.uniform(0.01, 0.03))
    
    return {
        "user_id": user_id,
        "recommendations": recommended,
        "algorithm": "collaborative_filtering_v2",
        "computed_in_ms": round(random.uniform(150, 400), 1)
    }

