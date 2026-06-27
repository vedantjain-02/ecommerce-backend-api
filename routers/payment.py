from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.payment import Payment
from models.order import Order
from schemas.payment import MakePaymentInput, PaymentResponse
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/payments", tags=["Payment Management"])

# Make Payments API
@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def make_payment(payload: MakePaymentInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    #verify order exists
    order = db.query(Order).filter(Order.order_id == payload.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="order record not found")
    
    #check that customer only pay for their order only
    if Order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=400, detail="This order belongs to another account.")
    
    #check payment is already exists
    existing_paid_payment = db.query(Payment).filter(Payment.order_id == payload.order_id, Payment.payment_status == "Succes").first()
    if existing_paid_payment:
        raise HTTPException(status_code=400, detail="This order has already been successfully paid")
    
    #checking that transaction id is used before
    duplicate_txn = db.query(Payment).filter(Payment.transaction_id == payload.transaction_id).first()
    if duplicate_txn:
        raise HTTPException(status_code=400, detail="Transaction id must be unique")
    
    try:
        assigned_status = "Success"

        # Create payment entry
        new_payment = Payment(
            order_id=payload.order_id,
            payment_method=payload.payment_method.value,
            transaction_id=payload.transaction_id,
            payment_status=assigned_status
        )
        db.add(new_payment)

        if assigned_status == "Success":
            order.payment_status = "Paid"
            order.order_status = "Packed"

        db.commit()
        db.refresh(new_payment)
        return new_payment
    
    except Exception as err:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Payment processing internal error: {str(err)}")
    

# Get all payments API
@router.get("", response_model=list[PaymentResponse])
def get_all_payments(db: Session=Depends(get_db), current_user: User= Depends(get_current_user)):
    if current_user.role == "admin":
        return db.query(Payment).order_by(Payment.created_at.desc()).all()
    
    #regular users
    return db.query(Payment).join(Order).filter(Order.user_id == current_user.id).order_by(Payment.created_at.desc()).all()

# Get payment by id API
@router.get("/{id}", response_model=PaymentResponse)
def get_payment_by_id(id: int, db: Session=Depends(get_db), current_user: User= Depends(get_current_user)):
    payment = db.query(Payment).filter(Payment.payment_id == id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    if payment.order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied to third party financial records")
    
    return payment
