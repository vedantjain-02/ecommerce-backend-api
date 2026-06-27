from sqlalchemy import Column, Integer, Text, ForeignKey,String, DateTime, func
from sqlalchemy.orm import relationship
from database import Base

class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    rating = Column(Integer, nullable=False)  
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    status = Column(String, default="active", nullable=False)

    # Relationships
    user = relationship("User")
    product = relationship("Product")