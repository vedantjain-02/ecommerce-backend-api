from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class CouponCreate(BaseModel):
    code: str = Field(..., min_length=3, description="Unique coupon code, e.g., SAVE20")
    discount_percent: int = Field(..., ge=1, le=100, description="Discount percentage value")
    expiry_date: Optional[date] = None
    active: Optional[bool] = True

class CouponUpdate(BaseModel):
    code: Optional[str] = None
    discount_percent: Optional[int] = Field(None, ge=1, le=100)
    expiry_date: Optional[date] = None
    active: Optional[bool] = None

class ApplyCouponInput(BaseModel):
    order_id: int
    coupon_code: str

class CouponResponse(BaseModel):
    coupon_id: int
    code: str
    discount_percent: int
    expiry_date: Optional[date]
    active: bool

    class Config:
        from_attributes = True