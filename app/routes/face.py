from fastapi import APIRouter, UploadFile, File
from app.controllers.face_controller import create_user, register_face, verify_face, identify_face
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut

router = APIRouter()

@router.post("/users")
def create_user_route(payload: CreateUserIn):
    return create_user(payload)

@router.post("/register/{external_id}")
def register_face_route(external_id: str, file: UploadFile = File(...), source: str = "unknown"):
    return register_face(external_id, file, source)

@router.post("/verify/{external_id}", response_model=VerifyOut)
def verify_face_route(external_id: str, file: UploadFile = File(...)):
    return verify_face(external_id, file)

@router.post("/identify", response_model=IdentifyOut)
def identify_face_route(file: UploadFile = File(...)):
    return identify_face(file)
