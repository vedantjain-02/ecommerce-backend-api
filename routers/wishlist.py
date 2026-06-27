from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.wishlist import Wishlist
from models.product import Product
from schemas.wishlist import WishlistAddInput, WishlistResponse
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/wishlist", tags=["Wishlist Management"])

#Add to wishlist API
@router.post("/add", response_model=WishlistResponse, status_code=status.HTTP_201_CREATED)
def add_to_wishlist(payload: WishlistAddInput, db: Session = Depends(get_db), current_user: User=Depends(get_current_user)):
    #verify product
    product = db.query(Product).filter(Product.product_id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    #check if the product is already in the user wishlist
    item_exists = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.product_id == payload.product_id
    ).first()
    if item_exists:
        raise HTTPException(status_code=400, detail="This product is already saved in your wishlist.")
    
    new_wishlist_entry = Wishlist(
        user_id=current_user.id,
        product_id=payload.product_id
    )
    db.add(new_wishlist_entry)
    db.commit()
    db.refresh(new_wishlist_entry)
    return new_wishlist_entry


# Get wishlsit API
@router.get("", response_model=List[WishlistResponse])
def get_wishlist(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    items = db.query(Wishlist).filter(Wishlist.user_id == current_user.id, Wishlist.status == "active").all()
    return items


# Delete wishlistAPI
@router.delete("/{id}", status_code=status.HTTP_200_OK)
def remove_from_wishlist(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    wishlist_item = db.query(Wishlist).filter(Wishlist.wishlist_id == id, Wishlist.status == "active").first()
    if not wishlist_item:
        raise HTTPException(status_code=404, detail="Wishlist not found")



    if wishlist_item.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action on this resource")

    wishlist_item.status = "inactive"
    db.commit()
    db.refresh(wishlist_item)
    return {"message": "Wishlist item removed successfully"}