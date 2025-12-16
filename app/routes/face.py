from fastapi import APIRouter, UploadFile, File, Depends, Form, Request
from app.controllers.face_controller import create_user, register_face, verify_face, identify_face
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut, validate_face_file
from app.db.config.database import get_db

router = APIRouter()

@router.post("/users")
async def create_user_route(payload: CreateUserIn, db=Depends(get_db)):
    return await create_user(payload, db)


MAX_FILE_SIZE = 10 * 1024 * 1024  # 2MB
ALLOWED_FORMATS = {"image/jpeg", "image/png"}

from typing import Optional

@router.post("/register")
async def register_face_route(
    external_id: str = Form(...),
    front: Optional[UploadFile] = File(None),
    left_profile: Optional[UploadFile] = File(None),
    left_mid: Optional[UploadFile] = File(None),
    right_mid: Optional[UploadFile] = File(None),
    right_profile: Optional[UploadFile] = File(None),
    request: Request = None,
    # Backward compatibility / Alternative single-file mode
    source: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    print(f"DEBUG_ROUTE: Received register request. external_id={external_id}")
    if request:
        form = await request.form()
        print(f"DEBUG_ROUTE: All form keys received: {list(form.keys())}")
    
    files_map = {}
    
    # 1. Handle specific named fields
    if front: files_map['front'] = front
    if left_profile: files_map['left_profile'] = left_profile
    if left_mid: files_map['left_mid'] = left_mid
    if right_mid: files_map['right_mid'] = right_mid
    if right_profile: files_map['right_profile'] = right_profile

    # 2. Handle generic 'source' + 'image' pattern
    if source and image:
        print(f"DEBUG_ROUTE: Found generic source='{source}' and image file.")
        if source in ['front', 'left_profile', 'left_mid', 'right_mid', 'right_profile']:
            files_map[source] = image
        else:
            return {"error": f"Invalid source '{source}'. Must be one of front, left_profile, left_mid, right_mid, right_profile"}

    if not files_map:
        return {"error": "No face images provided. Please provide specific fields (e.g., 'front') OR 'source' + 'image'."}

    if not files_map:
        return {"error": "No face images provided. Please provide at least one image."}

    for name, file in files_map.items():
        error = validate_face_file(file, MAX_FILE_SIZE, ALLOWED_FORMATS)
        if error:
            return {"error": f"Error in {name}: {error['error']}"}
    return await register_face(external_id, files_map)


@router.post("/verify/{external_id}", response_model=VerifyOut)
async def verify_face_route(external_id: str, file: UploadFile = File(...), db=Depends(get_db)):
    error = validate_face_file(file, MAX_FILE_SIZE, ALLOWED_FORMATS)
    if error:
        return error
    return await verify_face(external_id, file, db)

@router.post("/identify", response_model=IdentifyOut)
async def identify_face_route(image: UploadFile = File(...), db=Depends(get_db)):
    return await identify_face(image, db)
