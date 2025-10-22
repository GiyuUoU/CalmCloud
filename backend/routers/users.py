from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import User
from schemas import UserResponse
from auth import get_current_active_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.get("/profile/{user_id}", response_model=UserResponse)
async def get_user_profile(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    full_name: str = None,
    college_name: str = None,
    department: str = None,
    year_of_study: int = None,
    phone_number: str = None,
    emergency_contact: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if full_name:
        current_user.full_name = full_name
    if college_name:
        current_user.college_name = college_name
    if department:
        current_user.department = department
    if year_of_study:
        current_user.year_of_study = year_of_study
    if phone_number:
        current_user.phone_number = phone_number
    if emergency_contact:
        current_user.emergency_contact = emergency_contact
    
    db.commit()
    db.refresh(current_user)
    return current_user
