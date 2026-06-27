from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models.product import Category, Product
from schemas.product import ProductCreate, ProductUpdate, ProductResponse, CategorySearchRequest, BrandSearchRequest, SortRequest, ProductSearchRequest, IdRequest
from auth.dependencies import get_current_user
from models.user import User

router = APIRouter(prefix="/products", tags=["Product Management"])

def verify_seller(user: User):
    if user.role != "seller" and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Operation restricted to Sellers")
    
@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def add_product(product: ProductCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_seller(current_user)
    new_product = Product(**product.model_dump(), seller_id=current_user.id)
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

# Get all products API
@router.get("", response_model=List[ProductResponse])
def get_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    #return all products
    products = db.query(Product).filter(Product.status == "Active").all()
    return products

#filter by category API
@router.post("/category", response_model=List[ProductResponse])
def get_products_by_category(request: CategorySearchRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    #dispay a product of a particular category
    products = (
        db.query(Product)
        .join(Category)
        .filter(Category.category_name.ilike(f"%{request.category_name}%"), Product.status == "Active")
        .all()
    )

    return products

#filter by Brand API
@router.post("/brand", response_model=List[ProductResponse])
def get_products_by_brand(request: BrandSearchRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    #Display a product from a particular brand
    products = db.query(Product).filter(Product.brand.ilike(f"%{request.brand}%"), Product.status == "Active").all()
    return products 

#sorting by price API
@router.post("/sort", response_model=List[ProductResponse])
def sort_products_by_price(request: SortRequest,db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    #Sorting the products by price
    query = db.query(Product).filter(Product.status == "Active")

    if request.sort_by == "price_low":
        products = query.order_by(Product.price.asc()).all()
    elif request.sort_by == "price_high":
        products = query.order_by(Product.price.desc()).all()
    else:
        raise HTTPException(status_code=400, detail="Invalid sort parameter. Use 'price_low' or 'price_high'.")
    
    return products

@router.post("/search", response_model=List[ProductResponse])
def search_products(
request: ProductSearchRequest,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
    verify_seller(current_user)

    query = db.query(Product).filter(
        Product.product_name.ilike(f"%{request.name}%"),
        Product.status == "Active"
    )

    offset = (request.page - 1) * request.limit

    return query.offset(offset).limit(request.limit).all()


@router.post("/get-by-Id", response_model=ProductResponse)
def get_product_by_id(request: IdRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    verify_seller(current_user)
    product = db.query(Product).filter(Product.product_id == request.id, Product.status == "Active").first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/update", response_model=ProductResponse)
def update_product(request: IdRequest, updated_fields: ProductUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_seller(current_user)
    product = db.query(Product).filter(Product.product_id == request.id, Product.status == "Active").first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Secure validation: Check if seller owns this specific item
    if product.seller_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action on this listing")

    for key, value in updated_fields.model_dump(exclude_unset=True).items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)
    return product

@router.delete("/delete", status_code=status.HTTP_200_OK)
def delete_product(request: IdRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_seller(current_user)
    product = db.query(Product).filter(Product.product_id == request.id, Product.status == "Active").first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product.seller_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized action")

    product.status = "inactive"
    db.commit()
    db.refresh(product)
    return {"message": "Product deleted successfully"}
