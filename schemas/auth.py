from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserRegister(BaseModel):
    full_name: str
    email : EmailStr
    password: str = Field(..., min_length=6)
    mobile : Optional[str] = None
    role : str = "customer"

class UserLogin(BaseModel):
    email : EmailStr
    password : str

class Token(BaseModel):
    access_token : str
    token_type : str = "bearer"

class UserProfileResponse(BaseModel):
    id : int
    name : str = Field(..., alias="full_name")
    email : EmailStr
    role : str

    class config:
        from_attributes = True
        populate_by_name = True

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str