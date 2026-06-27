from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional, List

# __ Category Schemas ____
class CategoryIdRequest(BaseModel):
    id: int

class CategoryUpdate(BaseModel):
    id: int
    category_name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None

class CategoryCreate(BaseModel):
    category_name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None

class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

# __ Product Image Schemas __
class ProductImageResponse(BaseModel):
    image_id: int
    product_id: int
    image_url: str

    class Config:
        from_attributes = True

class ProductImageListResponse(BaseModel):
    product_id: int
    images: List[ProductImageResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True

class IdRequest(BaseModel):
    id : int

# Product Schemas

class CategorySearchRequest(BaseModel):
    category_name: str

class BrandSearchRequest(BaseModel):
    brand: str

class SortRequest(BaseModel):
    sort_by : str

class ProductSearchRequest(BaseModel):
    name: str
    page: int = 1
    limit: int = 10

class IdRequest(BaseModel):
    id : int
    
class ProductCreate(BaseModel):
    product_name: str
    category_id: int
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    brand: Optional[str] = None

class ProductUpdate(BaseModel):
    product_name: Optional[str]= None
    category_id: Optional[int]= None
    description: Optional[str] = None
    price: Optional[Decimal]= Field(None, ge=0)
    brand: Optional[str] = None
    status: Optional[str] = None

class ProductResponse(BaseModel):
    product_id: int
    seller_id: int
    category_id: int
    product_name: str
    description: Optional[str]= None
    price: Decimal
    stock: int
    brand: Optional[str] = None
    status: str
    images: List[ProductImageResponse] = Field(default_factory=list)
    
    class Config:
        from_attributes = True

