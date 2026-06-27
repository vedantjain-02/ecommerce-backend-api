from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import get_db
from models.user import User
from models.product import Product
from models.order import Order, OrderItem
from models.wishlist import Wishlist
from models.cart import Cart, CartItem
from schemas.dashboard import AdminDashboardResponse, SellerDashboardResponse, CustomerDashboardResponse
from schemas.product import ProductResponse
from schemas.order import OrderResponse
from auth.dependencies import get_current_user


router = APIRouter(prefix="/dashboard", tags=["Dashboard and Analytics"])

def verify_admin(user: User):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin authorization required.")

def verify_seller(user: User):
    if user.role != "seller" and user.role != "admin":
        raise HTTPException(status_code=403, detail="Seller authorization required.")
    
# Admin Dashboard API
@router.get("/admin", response_model=AdminDashboardResponse)
def get_admin_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_admin(current_user)

    total_users = db.query(func.count(User.id)).scalar() or 0
    total_products = db.query(func.count(Product.product_id)).scalar() or 0
    total_orders = db.query(func.count(Order.order_id)).scalar() or 0

    pending_orders = db.query(func.count(Order.order_id)).filter(
        Order.order_status == "Pending"
    ).scalar() or 0
    
    total_sales = db.query(func.sum(Order.total_amount)).filter(
        Order.payment_status == "Paid"
    ).scalar() or 0

    return {
        "total_users": total_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "total_sales": total_sales
    }


#Seller Dashboard API
@router.get("/seller", response_model=SellerDashboardResponse)
def get_seller_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)): 
    verify_seller(current_user)

    my_products = db.query(func.count(Product.product_id)).filter(
        Product.seller_id == current_user.id
    ).scalar() or 0

    orders_received = db.query(func.count(Order.order_id)).join(OrderItem).join(Product).filter(
        Product.seller_id == current_user.id
    ).distinct().scalar() or 0

    revenue = db.query(func.sum(OrderItem.quantity * OrderItem.price_at_purchase)).join(Product).join(Order).filter(
        Product.seller_id == current_user.id,
        Order.payment_status == "Paid"
    ).scalar() or 0

    return {
        "my_products": my_products,
        "orders_received": orders_received,
        "revenue": revenue
    }

#Customer Dashboard API
@router.get("/customer", response_model=CustomerDashboardResponse)
def get_customer_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    orders = db.query(func.count(Order.order_id)).filter(Order.user_id == current_user.id).scalar() or 0
    wishlist_items = db.query(func.count(Wishlist.wishlist_id)).filter(Wishlist.user_id == current_user.id).scalar() or 0
    
    cart_items = db.query(func.sum(CartItem.quantity)).join(Cart).filter(
        Cart.user_id == current_user.id
    ).scalar() or 0

    return {
        "orders": orders,
        "wishlist_items": wishlist_items,
        "cart_items": cart_items
    }


# Low stock products API
@router.get("/products/low-stock", response_model=List[ProductResponse])
def get_low_stock_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    verify_seller(current_user)
    
    query = db.query(Product).filter(Product.stock < 5)
    
    
    if current_user.role != "admin":
        query = query.filter(Product.seller_id == current_user.id)
        
    return query.all()

#top selling products API
@router.get("/products/top-selling", response_model=List[ProductResponse])
def get_top_selling_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_admin(current_user)
    
    top_selling_ids = db.query(
        OrderItem.product_id, 
        func.sum(OrderItem.quantity).label("total_sold")
    ).group_by(OrderItem.product_id).order_by(func.sum(OrderItem.quantity).desc()).limit(5).all()

    # Extract ID numbers list 
    product_ids = [item.product_id for item in top_selling_ids if item.product_id is not None]
    
    if not product_ids:
        return []

    return db.query(Product).filter(Product.product_id.in_(product_ids)).all()


#Recent Orders API
@router.get("/orders/recent", response_model=List[OrderResponse])
def get_recent_orders(db: Session=Depends(get_db), current_user: User=Depends(get_current_user)):
    query = db.query(Order)

    if current_user.role != "admin" and current_user.role != "seller":
        query = query.filter(Order.user_id == current_user.id)

    return query.order_by(Order.created_at.desc()).limit(10).all()