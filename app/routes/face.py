from fastapi import APIRouter, UploadFile, File, Depends
from app.controllers.face_controller import create_user, register_face, verify_face, identify_face
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut, validate_face_file
from app.db.config.database import get_db

router = APIRouter()

@router.post("/users")
async def create_user_route(payload: CreateUserIn, db=Depends(get_db)):
    return await create_user(payload, db)


MAX_FILE_SIZE = 10 * 1024 * 1024  # 2MB
ALLOWED_FORMATS = {"image/jpeg", "image/png"}

@router.post("/register/{external_id}")
async def register_face_route(external_id: str, file: UploadFile = File(...), source: str = "unknown", db=Depends(get_db)):
    error = validate_face_file(file, MAX_FILE_SIZE, ALLOWED_FORMATS)
    if error:
        return error
    return await register_face(external_id, file, db, source)


@router.post("/verify/{external_id}", response_model=VerifyOut)
async def verify_face_route(external_id: str, file: UploadFile = File(...), db=Depends(get_db)):
    error = validate_face_file(file, MAX_FILE_SIZE, ALLOWED_FORMATS)
    if error:
        return error
    return await verify_face(external_id, file, db)

@router.post("/identify", response_model=IdentifyOut)
async def identify_face_route(file: UploadFile = File(...), db=Depends(get_db)):
    return await identify_face(file, db)
