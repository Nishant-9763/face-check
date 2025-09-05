from app.services import user_service
from fastapi import HTTPException

async def create_user(user, db):
    return await user_service.create_user(user, db)

async def get_users(db):
    return await user_service.get_users(db)

async def get_user(user_id, db):
    user = await user_service.get_user(user_id, db)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

async def update_user(user_id, user, db):
    return await user_service.update_user(user_id, user, db)

async def delete_user(user_id, db):
    return await user_service.delete_user(user_id, db)
