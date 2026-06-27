from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
from decimal import Decimal
from typing import List

from database import get_db
from models.coupon import Coupon
from models.order import Order
from schemas.coupon import CouponCreate, CouponUpdate, ApplyCouponInput, CouponResponse
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(tags=["Coupon Management"])

def verify_admin(user: User):
    if user.role !="admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admin can manage coupons.")

# Create coupon API
@router.post("/coupons", response_model=CouponResponse, status_code=status.HTTP_201_CREATED)
def create_coupon(payload: CouponCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)

    existing_coupon = db.query(Coupon).filter(Coupon.code == payload.code.upper()).first()
    if existing_coupon:
        raise HTTPException(status_code=400, detail="A coupon with this code already exists.")
    
    new_coupon = Coupon(
        code=payload.code.upper(),
        discount_percent=payload.discount_percent,
        expiry_date=payload.expiry_date,
        active=payload.active
    )
    db.add(new_coupon)
    db.commit()
    db.refresh(new_coupon)
    return new_coupon

#Get coupons API
@router.get("/coupons", response_model=List[CouponResponse])
def get_coupons(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Coupon).filter(Coupon.status == "active").all()

#Update coupon API
@router.put("/coupons/{id}", response_model=CouponResponse)
def update_coupon(id: int, payload: CouponUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)

    coupon= db.query(Coupon).filter(Coupon.coupon_id == id, Coupon.status == "active").first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
    
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key == "code" and value is not None:
            value = value.upper()
        setattr(coupon, key, value)

    db.commit()
    db.refresh(coupon)
    return coupon

#Delete coupon API
@router.delete("/coupons/{id}", status_code=status.HTTP_200_OK)
def delete_coupon(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)
    
    coupon = db.query(Coupon).filter(Coupon.coupon_id == id, Coupon.status == "active").first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Target coupon not found")
        
    coupon.status = "inactive"
    db.commit()
    db.refresh(coupon)
    return {"message" : "Coupon code removed successfully."}

# Apply Coupon API
@router.post("/apply-coupon", status_code=status.HTTP_200_OK)
def apply_coupon(payload: ApplyCouponInput, db: Session= Depends(get_db), current_user: User = Depends(get_current_user)):

    #verify order
    order = db.query(Order).filter(Order.order_id == payload.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action. This order belongs to another account.")
    
    if order.order_status != "Pending":
        raise HTTPException(status_code=400, detail="Coupons can only be applied while the order is Pending.")
    
    #find and apply coupon
    coupon = db.query(Coupon).filter(Coupon.code == payload.coupon_code.upper(), Coupon.status == "active").first()
    if not coupon or not coupon.active:
        raise HTTPException(status_code=400, detail="Invalid or inactive coupon code.")
    
    #check expiry date
    if coupon.expiry_date < date.today():
        raise HTTPException(status_code=400, detail="This coupon code has expired.")

    # Calculate the discount and update the order total
    discount_multiplier = Decimal(coupon.discount_percent) / Decimal(100)
    savings = order.total_amount * discount_multiplier
    new_total = order.total_amount - savings

    original_total = order.total_amount
    order.total_amount = new_total
    db.commit()

    return {
        "message": f"Coupon '{coupon.code}' applied successfully!",
        "order_id": order.order_id,
        "original_total": original_total,
        "discount_applied": f"{coupon.discount_percent}%",
        "total_savings": savings,
        "final_payable_amount": new_total
    }