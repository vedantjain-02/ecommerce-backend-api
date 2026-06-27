from sqlalchemy import Column, Integer, String, Boolean, Date
from database import Base

class Coupon(Base):
    __tablename__ = "coupons"

    coupon_id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False, index=True)
    discount_percent = Column(Integer, nullable=False)
    expiry_date = Column(Date, nullable=True)
    active = Column(Boolean, default=True, nullable=False)
    status = Column(String, default="active", nullable=False)
    