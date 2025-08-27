from fastapi import APIRouter, Depends, HTTPException
from app.controllers import user_controller
from app.validations.user import UserCreate, UserUpdate

router = APIRouter()

@router.post("/", response_model=dict)
def create_user(user: UserCreate):
    return user_controller.create_user(user)

@router.get("/", response_model=list)
def get_users():
    return user_controller.get_users()

@router.get("/{user_id}", response_model=dict)
def get_user(user_id: int):
    return user_controller.get_user(user_id)

@router.patch("/{user_id}", response_model=dict)
def update_user(user_id: int, user: UserUpdate):
    return user_controller.update_user(user_id, user)

@router.delete("/{user_id}", response_model=dict)
def delete_user(user_id: int):
    return user_controller.delete_user(user_id)
