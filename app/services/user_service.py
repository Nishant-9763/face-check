from app.db.config.database import SessionLocal
from app.db.models.user import User

def create_user(user):
    db = SessionLocal()
    db_user = User(name=user.name, email=user.email, password=user.password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    db.close()
    return {
        "id": db_user.id,
        "name": db_user.name,
        "email": db_user.email
        # Do not return password!
    }

def get_users():
    db = SessionLocal()
    users = db.query(User).all()
    db.close()
    return [{"id": u.id, "external_id": u.id, "display_name": u.name} for u in users]
    # return users

def get_user(user_id):
    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()
    result = None
    if user:
        result = {"id": user.id, "name": user.name, "email": user.email}
    db.close()
    return result

def update_user(user_id, user):
    db = SessionLocal()
    db_user = db.query(User).filter(User.id == user_id).first()
    result = None
    if db_user:
        for key, value in user.dict(exclude_unset=True).items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
        result = {"id": db_user.id, "name": db_user.name, "email": db_user.email}
    db.close()
    return result

def delete_user(user_id):
    db = SessionLocal()
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
    db.close()
    return {"result": "deleted"}
