"""
Order management API endpoints
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from enum import Enum


router = APIRouter(prefix="/orders", tags=["orders"])


class OrderStatus(str, Enum):
    """Order status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    """Order item model"""
    product_id: int
    quantity: int
    price: float


class OrderResponse(BaseModel):
    """Order response model"""
    id: int
    user_id: int
    items: List[OrderItem]
    total: float
    status: OrderStatus
    created_at: datetime


class CreateOrderRequest(BaseModel):
    """Create order request"""
    user_id: int
    items: List[OrderItem]


# Mock orders database
ORDERS_DB = {
    1: {
        "id": 1,
        "user_id": 1,
        "items": [{"product_id": 101, "quantity": 2, "price": 29.99}],
        "total": 59.98,
        "status": OrderStatus.COMPLETED,
        "created_at": datetime.now()
    },
}


@router.get("/", response_model=List[OrderResponse])
async def list_orders(user_id: Optional[int] = None, limit: int = 10, offset: int = 0):
    """
    List orders, optionally filtered by user, with pagination.

    CONSUMER: frontend-app shows order history
    CONSUMER: mobile-app shows order history
    """
    orders = list(ORDERS_DB.values())

    if user_id:
        orders = [o for o in orders if o["user_id"] == user_id]

    return [OrderResponse(**o) for o in orders[offset:offset + limit]]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int):
    """Get order by ID"""
    order = ORDERS_DB.get(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} not found"
        )
    
    return OrderResponse(**order)


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(request: CreateOrderRequest):
    """Create new order"""
    new_id = max(ORDERS_DB.keys()) + 1
    
    total = sum(item.quantity * item.price for item in request.items)
    
    new_order = {
        "id": new_id,
        "user_id": request.user_id,
        "items": [item.dict() for item in request.items],
        "total": total,
        "status": OrderStatus.PENDING,
        "created_at": datetime.now()
    }
    
    ORDERS_DB[new_id] = new_order
    
    return OrderResponse(**new_order)


@router.put("/{order_id}/status")
async def update_order_status(order_id: int, status: OrderStatus):
    """Update order status"""
    order = ORDERS_DB.get(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} not found"
        )
    
    order["status"] = status
    return OrderResponse(**order)

