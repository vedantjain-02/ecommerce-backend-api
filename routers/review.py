from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.review import Review
from models.product import Product
from models.order import Order, OrderItem
from schemas.review import ReviewCreate, ReviewUpdate, ReviewResponse, IdRequest
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(tags=["Reviews & Ratings"])

def verify_user(user: User):
    if user.role != "customer" and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only customer can give reviews ")
    
# Add Review API
@router.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def add_review(payload: ReviewCreate, db: Session = Depends(get_db), current_user: User=Depends(get_current_user)):

    verify_user(current_user)
    # Verify product exists
    product = db.query(Product).filter(Product.product_id == payload.product_id, Product.status == "Active").first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    #verify user has purchased this prodct before
    has_purchased = db.query(Order).join(OrderItem).filter(Order.user_id == current_user.id, OrderItem.product_id == payload.product_id, Order.order_status == "Delivered").first()

    if not has_purchased:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only review products that have been ordered and successfully delivered to you.")
    

    # Check if the user has already reviewed this product
    already_reviewed = db.query(Review).filter(
        Review.user_id == current_user.id, 
        Review.product_id == payload.product_id
    ).first()
    if already_reviewed:
        raise HTTPException(status_code=400, detail="You have already reviewed this product. Use PUT to modify it.")

    new_review = Review(
        user_id=current_user.id,
        product_id=payload.product_id,
        rating=payload.rating,
        comment=payload.comment
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review

# get product review APi
@router.post("/get-by-id", response_model=List[ReviewResponse])
def get_product_reviews(request: IdRequest, db: Session = Depends(get_db),current_user: User=Depends(get_current_user)):

    verify_user(current_user)
    #verify product
    product = db.query(Product).filter(Product.product_id == request.id, Product.status == "Active" ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    reviews = db.query(Review).filter(Review.product_id == id,  Review.status == "active").order_by(Review.created_at.desc()).all()
    return reviews


#Update Review API
@router.put("/reviews/update", response_model=ReviewResponse)
def update_review(request: IdRequest, payload: ReviewUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_user(current_user)
    review = db.query(Review).filter(Review.review_id == request.id, Review.status == "active").first()
    if not review:
        raise HTTPException(status_code=404, detail="Review record entry not found")
    
    if review.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action. You can only edit your own reviews.")

    if payload.rating is not None:
        review.rating = payload.rating
    if payload.comment is not None:
        review.comment = payload.comment

    db.commit()
    db.refresh(review)
    return review

# Delete review API
@router.delete("/reviews/{id}", status_code=status.HTTP_200_OK)
def delete_review(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    review = db.query(Review).filter(Review.review_id == id, Review.status == "active").first()
    if not review:
        raise HTTPException(status_code=404, detail="Review record entry not found")
    
    if review.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action. You can only delete your own reviews.")


    review.status = "inactive"
    db.commit()
    db.refresh(review)
    return{"message":"Review deleted successfully"}