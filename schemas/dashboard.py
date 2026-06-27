from pydantic import BaseModel
from decimal import Decimal

class AdminDashboardResponse(BaseModel):
    total_users: int
    total_products: int
    total_orders: int
    pending_orders: int
    total_sales: Decimal

class SellerDashboardResponse(BaseModel):
    my_products: int
    orders_received: int
    revenue: Decimal

class CustomerDashboardResponse(BaseModel):
    orders: int
    wishlist_items: int
    cart_items: int