"""
Shopping Cart API
🔥 Big Billion Day - High traffic endpoints
These get hit constantly as users add/remove items
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import time
import random
import math

router = APIRouter()

# Simulated cart database (in-memory)
CARTS_DB = {}


class CartItem(BaseModel):
    """Cart item model"""
    product_id: int
    quantity: int


@router.post("/add")
async def add_to_cart(user_id: int, item: CartItem):
    """
    Add item to cart - VERY frequent during Big Billion Day
    - Check product availability (DB query)
    - Update cart (DB write)
    - Recalculate totals (CPU work)
    - Check for offers (multiple DB queries)
    """
    # Check product exists and has stock (DB query)
    time.sleep(random.uniform(0.01, 0.03))
    
    # Get current cart (DB query)
    time.sleep(random.uniform(0.008, 0.02))
    
    if user_id not in CARTS_DB:
        CARTS_DB[user_id] = []
    
    # Add item to cart
    CARTS_DB[user_id].append({
        "product_id": item.product_id,
        "quantity": item.quantity,
        "added_at": datetime.utcnow().isoformat()
    })
    
    # Recalculate cart total (queries for each product price)
    total = 0
    for cart_item in CARTS_DB[user_id]:
        time.sleep(random.uniform(0.005, 0.015))  # Price lookup for each item
        total += random.uniform(10, 100) * cart_item["quantity"]
    
    # Check for applicable coupons (complex query)
    time.sleep(random.uniform(0.02, 0.06))
    
    # Update cart totals (DB write)
    time.sleep(random.uniform(0.01, 0.025))
    
    return {
        "cart_items": len(CARTS_DB[user_id]),
        "total": round(total, 2)
    }


@router.get("/{user_id}")
async def get_cart(user_id: int):
    """
    Get cart for user - Frequently called endpoint
    - Get cart items (DB query)
    - For EACH item: get product details (N+1!)
    - Calculate prices and offers
    - Check stock availability
    """
    # Get cart (DB query)
    time.sleep(random.uniform(0.01, 0.03))
    
    cart_items = CARTS_DB.get(user_id, [])
    
    # For EACH item, get product details (N+1 problem!)
    enriched_items = []
    for item in cart_items:
        # Get product details (DB query)
        time.sleep(random.uniform(0.01, 0.025))
        
        # Check real-time stock (DB query)
        time.sleep(random.uniform(0.008, 0.02))
        
        # Get applicable offers (DB query)
        time.sleep(random.uniform(0.01, 0.03))
        
        enriched_items.append({
            **item,
            "price": round(random.uniform(10, 100), 2),
            "stock_available": random.choice([True, True, True, False]),
            "offer_discount": round(random.uniform(0, 20), 1)
        })
    
    # Calculate total (CPU work)
    total = sum([item["price"] * item["quantity"] for item in enriched_items])
    
    return {
        "user_id": user_id,
        "items": enriched_items,
        "total": round(total, 2),
        "item_count": len(enriched_items)
    }


@router.post("/checkout/{user_id}")
async def checkout_cart(user_id: int):
    """
    Checkout - Most complex transaction!
    - Validate ALL items (multiple DB queries)
    - Reserve inventory (DB locks!)
    - Apply coupons (complex business logic)
    - Calculate shipping (external API)
    - Process payment (external API)
    - Create order (transaction with multiple INSERTs)
    - Send confirmations (external service)
    """
    # Get cart
    time.sleep(random.uniform(0.02, 0.05))
    cart_items = CARTS_DB.get(user_id, [])
    
    # Validate EACH item's stock (DB queries with locks!)
    for item in cart_items:
        # SELECT FOR UPDATE (DB lock - increases pool contention!)
        time.sleep(random.uniform(0.015, 0.04))
        
        # Check if still available
        time.sleep(random.uniform(0.01, 0.03))
    
    # Calculate shipping (external courier API call)
    time.sleep(random.uniform(0.08, 0.2))
    
    # Apply coupon validation (complex business rules + DB query)
    time.sleep(random.uniform(0.03, 0.08))
    
    # Process payment (external gateway - SLOW!)
    time.sleep(random.uniform(0.15, 0.4))
    
    # Create order transaction (BEGIN, INSERT into orders, INSERT into order_items, UPDATE inventory, COMMIT)
    time.sleep(random.uniform(0.05, 0.12))
    
    # Send confirmation email/SMS (external service)
    time.sleep(random.uniform(0.03, 0.08))
    
    # Clear cart
    CARTS_DB[user_id] = []
    
    return {
        "order_id": random.randint(10000, 99999),
        "status": "confirmed",
        "total": round(random.uniform(500, 5000), 2)
    }


@router.delete("/{user_id}/item/{product_id}")
async def remove_from_cart(user_id: int, product_id: int):
    """
    Remove item from cart - Frequent operation
    """
    # Get cart (DB query)
    time.sleep(random.uniform(0.01, 0.02))
    
    # Remove item
    if user_id in CARTS_DB:
        CARTS_DB[user_id] = [
            item for item in CARTS_DB[user_id]
            if item["product_id"] != product_id
        ]
    
    # Recalculate totals (DB queries for prices)
    time.sleep(random.uniform(0.015, 0.04))
    
    # Update cart (DB write)
    time.sleep(random.uniform(0.01, 0.025))
    
    return {"status": "removed"}


from datetime import datetime


