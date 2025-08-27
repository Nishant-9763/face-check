from app.services import user_service
from fastapi import HTTPException

def create_user(user):
    return user_service.create_user(user)

def get_users():
    return user_service.get_users()

def get_user(user_id):
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def update_user(user_id, user):
    return user_service.update_user(user_id, user)

def delete_user(user_id):
    return user_service.delete_user(user_id)
