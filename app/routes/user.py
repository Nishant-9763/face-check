from fastapi import APIRouter, Depends, HTTPException
from app.controllers import user_controller
from app.validations.user import UserCreate, UserUpdate
from app.db.config.database import get_db

router = APIRouter()

@router.post("/", response_model=dict)
async def create_user(user: UserCreate, db=Depends(get_db)):
    return await user_controller.create_user(user, db)

@router.get("/", response_model=list)
async def get_users(db=Depends(get_db)):
    return await user_controller.get_users(db)

@router.get("/{user_id}", response_model=dict)
async def get_user(user_id: int, db=Depends(get_db)):
    return await user_controller.get_user(user_id, db)

@router.patch("/{user_id}", response_model=dict)
async def update_user(user_id: int, user: UserUpdate, db=Depends(get_db)):
    return await user_controller.update_user(user_id, user, db)

@router.delete("/{user_id}", response_model=dict)
async def delete_user(user_id: int, db=Depends(get_db)):
    return await user_controller.delete_user(user_id, db)
