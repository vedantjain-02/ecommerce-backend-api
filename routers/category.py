from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.product import Category
from schemas.product import CategoryCreate, CategoryResponse, CategoryIdRequest, CategoryUpdate
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/categories", tags=["Category Management"])

def verify_admin(user: User):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only Admins can modify categories")
    
@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)
    db_category = db.query(Category).filter(Category.category_name == category.category_name).first()
    if db_category:
        raise HTTPException(status_code=400, detail="Category already exists")
    
    new_category = Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@router.get("", response_model=List[CategoryResponse])
def get_all_categories(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)
    return db.query(Category).filter(Category.status == "active").all()

@router.post("/get-by-id", response_model=CategoryResponse)
def get_category_by_id(
    request: CategoryIdRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    verify_admin(current_user)

    category = db.query(Category).filter(
        Category.category_id == request.id,
        Category.status == "active"
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return category

@router.put("/update", response_model=CategoryResponse)
def update_category(updated_data: CategoryUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)
    category = db.query(Category).filter(Category.category_id == updated_data.id, Category.status == "active").first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    category.category_name = updated_data.category_name
    category.description = updated_data.description
    db.commit()
    db.refresh(category)
    return category

@router.delete("/delete", status_code=status.HTTP_200_OK)
def delete_category(request: CategoryIdRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_admin(current_user)
    category = db.query(Category).filter(Category.category_id == request.id, Category.status == "active").first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    category.status = "inactive"
    db.commit()
    db.refresh(category)
    return {"message": "Category removed successfully"}