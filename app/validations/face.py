from typing import List, Optional
from pydantic import BaseModel

class CreateUserIn(BaseModel):
    external_id: str
    display_name: Optional[str] = None

class VerifyOut(BaseModel):
    match: bool
    distance: float
    threshold: float

class IdentifyCandidate(BaseModel):
    user_id: int
    external_id: Optional[str]
    display_name: Optional[str]
    distance: float

class IdentifyOut(BaseModel):
    candidates: List[IdentifyCandidate]
