from sqlalchemy import Column,String,Text, Integer, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key= True,
        index= True
    )

    full_name = Column(
        String,
        nullable= False
    )

    email = Column(
        String,
        unique = True,
        nullable = False,
        index= True
    )

    password = Column(
        String,
        nullable = True
    )

    role = Column(
        String,
        default = "customer"
    )

    mobile = Column(
        String,
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    seller_profile = relationship(
        "Seller",
        uselist=False,
        back_populates="user"
    )


class Seller(Base):
    __tablename__ = "sellers"

    seller_id = Column(
        Integer,
        primary_key = True,
        index= True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable= False
    )

    company_name = Column(
        String,
        nullable=False
    )

    gst_no = Column(
        String,
        nullable= True
    )

    address = Column(
        Text,
        nullable= True
    )

    user = relationship(
        "User",
        back_populates="seller_profile"
    )

