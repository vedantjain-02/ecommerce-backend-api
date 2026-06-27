from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
import shutil
import os
from typing import List

from database import get_db
from models.product import Product, ProductImage
from schemas.product import ProductImageResponse, ProductImageListResponse, IdRequest
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/products", tags = ["Product Image Management"])

UPLOAD_DIR = "static/product_images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def verify_seller(user: User):
    if user.role != "seller" and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Operation restricted to Sellers")
    

#upload Product images API
@router.post("/upload-image", response_model=ProductImageResponse, status_code=status.HTTP_201_CREATED)
async def upload_product_image(
    product_id: int = Form(...),
    file : UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    verify_seller(current_user)

    #check if product is exists
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    #check the products owner
    if product.seller_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detial="Unauthorized to upload images for thid product")
    
    #make a unique filename ro save 
    file_name = f"prod_{product_id}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, file_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Publicly accessible URL path
    image_url = f"/static/product_images/{file_name}"

    new_image = ProductImage(product_id=product_id, image_url=image_url)
    db.add(new_image)
    db.commit()
    db.refresh(new_image)
    return new_image


#Get all images API
@router.post("/get-by-id", response_model=List[ProductImageResponse])
def get_product_images(request: IdRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    # 1. Check if products exists
    product = db.query(Product).filter(Product.product_id == request.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    # 2.DATABASE FETCHING LOGIC
    images = db.query(ProductImage).filter(ProductImage.product_id == request.id).all()
    return images