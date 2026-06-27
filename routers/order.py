# app/routers/order.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal
from typing import List

from database import get_db
from models.cart import Cart, CartItem
from models.product import Product
from models.order import Order, OrderItem
from schemas.order import OrderCreate, UpdateStatusPayload, OrderResponse
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/orders", tags=["Order Management"])

# --- Helper Role Verification ---
def verify_admin(user: User):
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied. Admin privileges required."
        )

@router.post("/create", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Your shopping cart is empty")

    try:
        total_amount = Decimal("0.00")
        order_items_to_create = []

        for item in cart.items:
            # Query product record and apply a row lock for thread safety
            product = db.query(Product).filter(Product.product_id == item.product_id).with_for_update().first()
            
            if not product or product.status != "Active":
                raise HTTPException(status_code=400, detail=f"Product '{item.product.product_name}' is unavailable.")
            
            
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Inadequate stock for '{product.product_name}'. Available: {product.stock}, Requested: {item.quantity}."
                )

            # Logic: Calculate total & Reduce stock execution
            product.stock -= item.quantity
            item_subtotal = Decimal(str(product.price)) * item.quantity
            total_amount += item_subtotal

            # Logic: Create order items staging
            order_item = OrderItem(
                product_id=product.product_id,
                quantity=item.quantity,
                price_at_purchase=product.price
            )
            order_items_to_create.append(order_item)

        # Logic: Create order parent entity
        new_order = Order(
            user_id=current_user.id,
            total_amount=total_amount,
            shipping_address=payload.shipping_address,
            payment_status="Pending",
            order_status="Pending"
        )
        db.add(new_order)
        db.flush()  # Populates new_order.order_id

        # Bind staged line items to our verified order database id
        for order_item in order_items_to_create:
            order_item.order_id = new_order.order_id
            db.add(order_item)

        # Flush shopping cart completely following a successful checkout order creation
        db.query(CartItem).filter(CartItem.cart_id == cart.cart_id).delete()
        
        db.commit()
        db.refresh(new_order)
        return new_order

    except Exception as err:
        db.rollback()
        if isinstance(err, HTTPException):
            raise err
        raise HTTPException(status_code=500, detail=f"Order creation transaction failed: {str(err)}")


# 2. GET ALL ORDERS (GET /orders)
@router.get("", response_model=List[OrderResponse])
def get_all_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Display orders. Customers view their own personal history, Admins can inspect globally.
    """
    if current_user.role == "admin":
        return db.query(Order).order_by(Order.created_at.desc()).all()
    
    return db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.created_at.desc()).all()


# 3. GET ORDER BY ID (GET /orders/{id})
@router.get("/{id}", response_model=OrderResponse)
def get_order_by_id(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Display one single detailed order with attached products metadata mapping.
    """
    order = db.query(Order).filter(Order.order_id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Requested order record not found")
    
    # Restrict visibility profile rules
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized access to this order details.")
        
    return order


# 4. UPDATE ORDER STATUS (PUT /orders/{id}/status)
@router.put("/{id}/status", response_model=OrderResponse)
def update_order_status(id: int, payload: UpdateStatusPayload, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Admin updates order pipeline handling steps status values.
    """
    verify_admin(current_user)
    
    order = db.query(Order).filter(Order.order_id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Target order instance to modify not found")
    
    order.order_status = payload.status.value
    
    # Automatically adjust accompanying financial state details if marked delivered
    if payload.status == "Delivered":
        order.payment_status = "Paid"

    db.commit()
    db.refresh(order)
    return order


# 5. CANCEL/DELETE ORDER (DELETE /orders/{id})
@router.delete("/{id}", status_code=status.HTTP_200_OK)
def cancel_order(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Cancel order and safely return reserved items back to the active catalog stock pools.
    """
    order = db.query(Order).filter(Order.order_id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order timeline target record not found")
    
    # Protection rules: Only the original owner or an Admin can trigger cancellations
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Action prohibited on this resource record")

    # Business standard protection rule: Do not allow cancellation on items already shipped/delivered
    if order.order_status in ["Shipped", "Delivered"]:
        raise HTTPException(status_code=400, detail=f"Cannot cancel orders that are already {order.order_status.lower()}")

    try:
        # Replenish product quantities back to inventory stock metrics
        for item in order.items:
            product = db.query(Product).filter(Product.product_id == item.product_id).first()
            if product:
                product.stock += item.quantity
        
        # Shift status to Cancelled rather than wiping raw record row completely for audit purposes
        order.order_status = "Cancelled"
        db.commit()
        
        return {"message": f"Order {id} has been cancelled successfully. Inventory has been replenished."}
        
    except Exception as err:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Cancellation process dropped: {str(err)}")