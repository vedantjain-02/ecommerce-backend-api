from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.auth import UserRegister, UserLogin, Token, UserProfileResponse, ChangePasswordRequest
from auth.utils import hash_password, verify_password, create_access_token
from auth.dependencies import get_current_user


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user_data : UserRegister, db: Session = Depends(get_db)):
    exsisting_user = db.query(User).filter(User.email == user_data.email).first()

    # checking if the user is exists or not 
    if exsisting_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # now we will create a new user record
    hashed_pwd = hash_password(user_data.password)
    new_user = User(
        full_name = user_data.full_name,
        email = user_data.email,
        password = hashed_pwd,
        mobile = user_data.mobile,
        role = user_data.role.lower()

    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return{"message": "User Registered Successfully"}


@router.post("/login", response_model=Token)
def login( credentials: UserLogin, db: Session = Depends(get_db)):
    
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}



@router.get("/profile", response_model=UserProfileResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    password_data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. check if old password is correct or not
    if not verify_password(password_data.old_password, current_user.password):
      raise HTTPException(
          status_code=status.HTTP_400_BAD_REQUEST,
          detail="Incorrect Old Password"
      )
    
    # 2. check if old password doesn't match with new password
    if password_data.old_password == password_data.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="new password must be different from old password"
        )
    
    # 3. 
    current_user.password = hash_password(password_data.new_password)

    # 4.5
    db.commit()
    return {"message" : "Password Successfully Changed!"}