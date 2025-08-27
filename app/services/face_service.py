import numpy as np
from fastapi import HTTPException
from app.db.config.database import SessionLocal
from app.db.models.user import User
from app.db.models.user_face import UserFace
from app.utils.face_utils import load_image_rgb, extract_embedding, cosine_distance
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut, IdentifyCandidate

class FaceService:
    def create_user(self, payload: CreateUserIn):
        db = SessionLocal()
        db_user = db.query(User).filter(User.id == payload.external_id).first()
        if db_user:
            db_user.display_name = payload.display_name
        else:
            db_user = User(external_id=payload.external_id, display_name=payload.display_name)
            db.add(db_user)
        db.commit()
        db.refresh(db_user)
        result = {"id": db_user.id, "external_id": db_user.external_id, "display_name": db_user.display_name}
        db.close()
        return result

    def register_face(self, external_id: str, file, source: str = "unknown"):
        img_bytes = file.file.read()
        img_rgb = load_image_rgb(img_bytes)
        emb = extract_embedding(img_rgb)
        db = SessionLocal()
        user = db.query(User).filter(User.id == external_id).first()
        if not user:
            db.close()
            raise HTTPException(status_code=404, detail="User not found. Create the user first at /users")
        db_face = UserFace(user_id=user.id, embedding=emb.tolist(), source=source)
        db.add(db_face)
        db.commit()
        db.refresh(db_face)
        result = {"status": "registered", "user_id": user.id, "face_id": db_face.id}
        db.close()
        return result

    def verify_face(self, external_id: str, file):
        img_bytes = file.file.read()
        img_rgb = load_image_rgb(img_bytes)
        probe = extract_embedding(img_rgb)
        db = SessionLocal()
        user = db.query(User).filter(User.id == external_id).first()
        if not user:
            db.close()
            raise HTTPException(status_code=404, detail="User not found")
        faces = db.query(UserFace).filter(UserFace.user_id == user.id).all()
        db.close()
        if not faces:
            raise HTTPException(status_code=404, detail="No reference faces found for this user")
        dists = [cosine_distance(probe, np.array(face.embedding, dtype=np.float32)) for face in faces]
        best = min(dists)
        threshold = 0.38  # You can load from settings
        return VerifyOut(match=best <= threshold, distance=best, threshold=threshold)

    def identify_face(self, file):
        img_bytes = file.file.read()
        img_rgb = load_image_rgb(img_bytes)
        probe = extract_embedding(img_rgb)
        db = SessionLocal()
        faces = db.query(UserFace).all()
        db.close()
        candidates = []
        for face in faces:
            dist = cosine_distance(probe, np.array(face.embedding, dtype=np.float32))
            if dist <= 0.42:  # You can load from settings
                candidates.append(IdentifyCandidate(user_id=face.user_id, external_id=None, display_name=None, distance=dist))
        candidates.sort(key=lambda x: x.distance)
        return IdentifyOut(candidates=candidates)
