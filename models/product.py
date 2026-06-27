from sqlalchemy import Column, Integer, String, Text, DECIMAL, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base



class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, index=True)
    
    # Added missing comma here
    category_name = Column(String, unique=True, nullable=False, index=True)
    
    description = Column(Text, nullable=True)

    status = Column(String, default="active", nullable=False)

    
    # Capitalized "Product" to match the class name
    products = relationship("Product", back_populates="category", cascade="all, delete-orphan")


class Product(Base):
    __tablename__ = "products"

    # Fixed "Primary_key" to lowercase "primary_key"
    product_id = Column(Integer, primary_key=True, index=True)
    seller_id  = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.category_id", ondelete="RESTRICT"), nullable=False)
    product_name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    brand = Column(String, nullable=True, index=True)
    status = Column(String, default="Active") # Active/Inactive

    # Relationships
    category = relationship("Category", back_populates="products")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")


class ProductImage(Base):
    __tablename__ = "product_images"

    image_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String, nullable=False)

    # Relationship to match the Product class
    product = relationship("Product", back_populates="images")