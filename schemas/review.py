from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class IdRequest(BaseModel):
    id: int

class ReviewCreate(BaseModel):
    product_id: int
    rating: int = Field(..., ge=1, le=5, description="Rating must be between 1 and 5 stars")
    comment: Optional[str] = None

class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating must be between 1 and 5 stars")
    comment: Optional[str] = None

class UserReviewSummary(BaseModel):
    id: int
    full_name: str

    class Config:
        from_attributes = True


class ReviewResponse(BaseModel):
    review_id: int
    product_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime
    user: UserReviewSummary  

    class Config:
        from_attributes = True