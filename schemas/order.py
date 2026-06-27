from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime
from typing import List, Optional
from enum import Enum

class OrderStatusEnum(str, Enum):
    PENDING = "Pending"
    PACKED = "Packed"
    SHIPPED = "Shipped"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"

class OrderCreate(BaseModel):
    shipping_address: str

class UpdateStatusPayload(BaseModel):
    status: OrderStatusEnum

class OrderItemResponse(BaseModel):
    order_item_id: int
    product_id: Optional[int]
    quantity: int
    price_at_purchase: Decimal

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    order_id: int
    user_id: int
    total_amount: Decimal
    shipping_address: str
    payment_status: str
    order_status: str
    created_at: datetime
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True

class IdRequest(BaseModel):
    id: int