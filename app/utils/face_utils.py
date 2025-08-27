import io
import numpy as np
from PIL import Image
from fastapi import HTTPException
from insightface.app import FaceAnalysis

face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
face_app.prepare(ctx_id=0, det_size=(640, 640))

def load_image_rgb(file_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return np.array(img)

def extract_embedding(img_rgb: np.ndarray) -> np.ndarray:
    faces = face_app.get(img_rgb)
    if not faces:
        raise HTTPException(status_code=422, detail="No face detected")
    faces.sort(key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]), reverse=True)
    emb = faces[0].normed_embedding
    if emb is None or len(emb) == 0:
        raise HTTPException(status_code=500, detail="Failed to compute embedding")
    return emb.astype(np.float32)

def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(1.0 - float(np.dot(a, b)))
