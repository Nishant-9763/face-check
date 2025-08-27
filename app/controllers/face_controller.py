from fastapi import HTTPException, UploadFile, File
from app.services.face_service import FaceService
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut

face_service = FaceService()

def create_user(payload: CreateUserIn):
    return face_service.create_user(payload)

def register_face(external_id: str, file: UploadFile, source: str = "unknown"):
    return face_service.register_face(external_id, file, source)

def verify_face(external_id: str, file: UploadFile):
    return face_service.verify_face(external_id, file)

def identify_face(file: UploadFile):
    return face_service.identify_face(file)
