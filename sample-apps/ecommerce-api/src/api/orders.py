"""
Orders API endpoints
Simulates order processing with database writes
🔥 Enhanced with Big Billion Day complexity
"""

from fastapi import APIRouter, HTTPException, Body
from typing import List, Optional
from pydantic import BaseModel
import time
import random
import math
from datetime import datetime

router = APIRouter()

# Simulated orders database
ORDERS_DB = []

# Simulated products database (shared with products.py for price lookups)
PRODUCTS_DB = [
    {"id": i, "name": f"Product {i}", "price": round(random.uniform(10, 1000), 2), "stock": random.randint(0, 100)}
    for i in range(1, 1001)
]


class OrderCreate(BaseModel):
    """Order creation request"""
    product_ids: List[int]
    user_id: int


@router.post("/")
async def create_order(order: OrderCreate = Body(...)):
    """
    Create a new order
    🔥 BIG BILLION DAY COMPLEXITY:
    - Multi-step database transaction (BEGIN, INSERT, UPDATE, COMMIT)
    - Inventory validation queries (one per product)
    - Payment gateway call (external service)
    - Tax calculation (complex business logic)
    - Fraud detection check (ML model inference simulation)
    - Email/notification service call
    """
    # Step 1: Begin transaction (DB connection acquired - pool pressure!)
    time.sleep(random.uniform(0.01, 0.03))
    
    # Step 2: Validate inventory for EACH product (N queries = connection pool pressure!)
    total_price = 0
    for product_id in order.product_ids:
        # Each product requires a DB query to check stock
        time.sleep(random.uniform(0.008, 0.02))  # DB pool wait time increases under load!
        
        # Simulate price lookup
        product = next((p for p in PRODUCTS_DB if p["id"] == product_id), None)
        if product:
            total_price += product["price"]
    
    # Step 3: Calculate tax (CPU intensive computation)
    # More threads = faster tax calculation for concurrent orders
    import math
    tax_rate = 0.18
    # Simulate complex tax calculation (GST calculation for Indian e-commerce)
    for i in range(100):  # CPU work
        _ = math.pow(total_price * tax_rate, 1.1) / (i + 1)
    
    total_with_tax = total_price * (1 + tax_rate)
    
    # Step 4: Fraud detection (simulates ML model inference - CPU intensive!)
    # Benefits from thread pool - multiple orders can run fraud check in parallel
    time.sleep(random.uniform(0.05, 0.15))
    import json
    fraud_score = sum([math.log(i + 1) for i in range(50)]) / 50
    
    # Step 5: Payment gateway call (external service - network latency!)
    # Simulates Razorpay/Stripe API call
    time.sleep(random.uniform(0.1, 0.3))  # External service latency
    payment_status = random.choice(["success", "success", "success", "pending"])
    
    # Step 6: Insert order (DB write with multiple INSERTs)
    time.sleep(random.uniform(0.02, 0.06))
    
    order_data = {
        "id": len(ORDERS_DB) + 1,
        "user_id": order.user_id,
        "product_ids": order.product_ids,
        "total": round(total_with_tax, 2),
        "status": payment_status,
        "created_at": datetime.utcnow().isoformat(),
        "tax_amount": round(total_price * tax_rate, 2),
        "fraud_score": round(fraud_score, 3)
    }
    
    ORDERS_DB.append(order_data)
    
    # Step 7: Send notification (external service call)
    time.sleep(random.uniform(0.02, 0.08))
    
    # Step 8: Commit transaction
    time.sleep(random.uniform(0.01, 0.02))
    
    return order_data


@router.get("/{order_id}")
async def get_order(order_id: int):
    """Get order details"""
    # Simulate database query
    time.sleep(random.uniform(0.01, 0.03))
    
    order = next((o for o in ORDERS_DB if o["id"] == order_id), None)
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order


@router.get("/user/{user_id}")
async def get_user_orders(user_id: int):
    """
    Get all orders for a user
    🔥 BIG BILLION DAY COMPLEXITY - CLASSIC N+1 PROBLEM:
    - Initial query to get order IDs
    - N separate queries for each order detail (BAD!)
    - For each order: product details query
    - For each product: review summary query
    - Delivery status check (external service)
    
    This is THE killer query that needs DB pool optimization!
    Under heavy load, bad configs will timeout here!
    """
    # Initial query to get user's order IDs
    time.sleep(random.uniform(0.03, 0.08))
    
    user_orders = [o for o in ORDERS_DB if o["user_id"] == user_id]
    
    # THE N+1 PROBLEM! Each order requires additional queries
    # This is where DB connection pool size MATTERS MOST
    for order in user_orders:
        # Query 1: Get order details
        time.sleep(random.uniform(0.015, 0.04))
        
        # Query 2: Get product details for EACH product in order (another N queries!)
        for product_id in order.get("product_ids", []):
            time.sleep(random.uniform(0.008, 0.025))  # DB pool contention!
            
            # For each product, get current price and stock
            product = next((p for p in PRODUCTS_DB if p["id"] == product_id), None)
            if product:
                # Calculate price difference (CPU work)
                import math
                price_diff = math.sqrt(abs(product["price"] - order["total"]))
        
        # Query 3: Get delivery status (external service call per order)
        time.sleep(random.uniform(0.05, 0.15))  # External API latency
        
        order["delivery_status"] = random.choice([
            "processing", "shipped", "in_transit", "delivered"
        ])
        
        # Query 4: Get payment details (another DB query)
        time.sleep(random.uniform(0.01, 0.03))
        
        order["payment_info"] = {
            "method": random.choice(["UPI", "Card", "Wallet", "COD"]),
            "status": order.get("status", "pending")
        }
    
    return {
        "user_id": user_id,
        "orders": user_orders,
        "total": len(user_orders)
    }


@router.get("/recent")
async def get_recent_orders(limit: int = 50):
    """
    Get recent orders across all users - Big Billion Day dashboard
    Heavy query with sorting and filtering
    """
    # Complex query with ORDER BY and LIMIT
    time.sleep(random.uniform(0.05, 0.15))
    
    recent = ORDERS_DB[-limit:] if len(ORDERS_DB) > limit else ORDERS_DB
    
    # Enrich each order (DB queries)
    for order in recent:
        time.sleep(random.uniform(0.01, 0.03))
    
    return {"recent_orders": recent, "total": len(recent)}


@router.get("/stats")
async def get_order_stats():
    """
    Get order statistics - Dashboard endpoint
    Heavy aggregations across entire orders table
    """
    # Multiple aggregation queries
    time.sleep(random.uniform(0.1, 0.3))
    
    # Simulate COUNT, SUM, AVG queries
    total_orders = len(ORDERS_DB)
    total_revenue = sum([o.get("total", 0) for o in ORDERS_DB])
    
    # CPU intensive calculations
    avg_order_value = total_revenue / (total_orders + 1)
    
    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "avg_order_value": round(avg_order_value, 2),
        "orders_last_hour": random.randint(100, 5000)
    }

