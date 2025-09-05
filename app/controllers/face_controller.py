from fastapi import HTTPException, UploadFile, File
from app.services.face_service import FaceService
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut

face_service = FaceService()

async def create_user(payload: CreateUserIn, db):
    return await face_service.create_user(payload, db)

async def register_face(external_id: str, file: UploadFile, db, source: str = "unknown"):
    return await face_service.register_face(external_id, file, db, source)

async def verify_face(external_id: str, file: UploadFile, db):
    return await face_service.verify_face(external_id, file, db)

async def identify_face(file: UploadFile, db):
    return await face_service.identify_face(file, db)
