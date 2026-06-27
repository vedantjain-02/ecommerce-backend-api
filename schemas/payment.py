from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import Optional

class PaymentMethodEnum(str, Enum):
    UPI= "UPI"
    CARD = "Card"
    COD = "COD"

class MakePaymentInput(BaseModel):
    order_id: int
    payment_method: PaymentMethodEnum
    transaction_id: str=Field(..., min_length=3, description="Unique bank transaction reference string")

class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    payment_method: str
    transaction_id: Optional[str]
    payment_status: str
    created_at: datetime

    class Config:
        from_attributes = True