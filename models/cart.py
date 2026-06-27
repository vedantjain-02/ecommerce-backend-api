# app/models/cart.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from database import Base

class Cart(Base):
    __tablename__ = "carts"

    cart_id = Column(
        Integer,
        primary_key=True,
        index=True
        )
    
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        unique=True, 
        nullable=False
        )
    

    created_at = Column(
        DateTime, 
        server_default=func.now()
        )
    

    updated_at = Column(
        DateTime, 
        server_default=func.now(), 
        onupdate=func.now()
        )

    # Relationships
    user = relationship("User")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")

class CartItem(Base):
    __tablename__ = "cart_items"

    item_id = Column(
        Integer, 
        primary_key=True, 
        index=True
        )
    
    cart_id = Column(
        Integer, 
        ForeignKey("carts.cart_id", ondelete="CASCADE"), 
        nullable=False
        )
    

    product_id = Column(
        Integer, 
        ForeignKey("products.product_id", ondelete="CASCADE"), 
        nullable=False
        )
    

    quantity = Column(
        Integer, 
        default=1, 
        nullable=False
        )

    # Relationships
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product")