from fastapi import FastAPI
from app.routes import user, face

def register_routes(app: FastAPI):
    app.include_router(user.router, prefix="/v1/users", tags=["Users"])
    app.include_router(face.router, prefix="/v2/users", tags=["Face Recognition"])
