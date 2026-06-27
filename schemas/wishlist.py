from pydantic import BaseModel
from decimal import Decimal
from typing import Optional

class WishlistAddInput(BaseModel):
    product_id: int

class WishlistProductSummary(BaseModel):
    product_id: int
    product_name: str
    price: Decimal
    brand: Optional[str] = None
    status: str

    class config:
        from_attributes = True

class WishlistResponse(BaseModel):
    wishlist_id: int
    user_id: int
    product: WishlistProductSummary

    class config:
        from_sttributes = True