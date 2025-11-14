from typing import List, Optional
from pydantic import BaseModel

class CreateUserIn(BaseModel):
    external_id: str
    display_name: Optional[str] = None

class VerifyOut(BaseModel):
    match: bool
    # distance: float
    threshold: float
    user_name: str
    # name:str
    user_name:str

class IdentifyCandidate(BaseModel):
    user_id: int
    external_id: Optional[str]
    display_name: Optional[str]
    distance: float
    match_percentage: float

class IdentifyOut(BaseModel):
    candidate: Optional[IdentifyCandidate]


from fastapi import UploadFile

def validate_face_file(file: UploadFile, max_size: int, allowed_formats: set):
    if file.content_type not in allowed_formats:
        return {"error": "Invalid file format. Only JPEG and PNG are allowed."}
    contents = None
    try:
        contents = file.file.read()
    except Exception:
        return {"error": "Could not read file."}
    if len(contents) > max_size:
        return {"error": "File too large. Max size is 2MB."}
    file.file.seek(0)
    return None
