# app/schemas/cart.py
from pydantic import BaseModel, Field
from decimal import Decimal
from typing import List

class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(1, ge=1, description="Quantity must be at least 1")

class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1, description="Updated quantity must be at least 1")

class ProductCartSummary(BaseModel):
    product_id: int
    product_name: str
    price: Decimal
    brand: str | None = None

    class Config:
        from_attributes = True

class CartItemResponse(BaseModel):
    item_id: int
    product: ProductCartSummary
    quantity: int
    subtotal: Decimal

    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    cart_id: int
    items: List[CartItemResponse]
    grand_total: Decimal

    class Config:
        from_attributes = True

class Idrequest(BaseModel):
    cart_id: int