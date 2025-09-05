from sqlalchemy.future import select
from app.db.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession

async def create_user(user, db: AsyncSession):
    db_user = User(name=user.name, email=user.email, password=user.password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return {
        "id": db_user.id,
        "name": db_user.name,
        "email": db_user.email
        # Do not return password!
    }

async def get_users(db: AsyncSession):
    result = await db.execute(select(User).order_by(User.id.desc()))
    users = result.scalars().all()
    return [{"id": u.id, "external_id": u.id, "name": u.name, "email":u.email,} for u in users]

async def get_user(user_id, db: AsyncSession):
    result = await db.execute(select(User).filter(User.id == user_id))
    user = result.scalars().first()
    if user:
        return {"id": user.id, "name": user.name, "email": user.email}
    return None

async def update_user(user_id, user, db: AsyncSession):
    result = await db.execute(select(User).filter(User.id == user_id))
    db_user = result.scalars().first()
    if db_user:
        for key, value in user.dict(exclude_unset=True).items():
            setattr(db_user, key, value)
        await db.commit()
        await db.refresh(db_user)
        return {"id": db_user.id, "name": db_user.name, "email": db_user.email}
    return None

async def delete_user(user_id, db: AsyncSession):
    result = await db.execute(select(User).filter(User.id == user_id))
    db_user = result.scalars().first()
    if db_user:
        await db.delete(db_user)
        await db.commit()
    return {"result": "deleted"}
