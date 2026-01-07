"""
Users API endpoints
"""

from fastapi import APIRouter, HTTPException
import time
import random

router = APIRouter()

# Simulated users database
USERS_DB = [
    {"id": i, "username": f"user{i}", "email": f"user{i}@example.com"}
    for i in range(1, 101)  # 100 users
]


@router.get("/{user_id}")
async def get_user(user_id: int):
    """Get user details"""
    # Simulate database query
    time.sleep(random.uniform(0.01, 0.03))
    
    user = next((u for u in USERS_DB if u["id"] == user_id), None)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.get("/")
async def list_users(skip: int = 0, limit: int = 20):
    """List users"""
    # Simulate database query
    time.sleep(random.uniform(0.02, 0.05))
    
    users = USERS_DB[skip : skip + limit]
    
    return {
        "users": users,
        "total": len(USERS_DB),
        "skip": skip,
        "limit": limit
    }

