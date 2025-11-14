import numpy as np
from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.user import User
from app.db.models.user_face import UserFace
from app.utils.face_utils import load_image_rgb, extract_embedding, cosine_distance
from app.validations.face import CreateUserIn, VerifyOut, IdentifyOut, IdentifyCandidate

class FaceService:
    async  def create_user(self, payload: CreateUserIn, db: AsyncSession):
        """
        Creates or updates a user using a non-blocking async DB session.
        """
        # Asynchronously query the database
        result = await db.execute(select(User).filter(User.id == payload.external_id))
        db_user = result.scalars().first()

        if db_user:
                db_user.display_name = payload.display_name
        else:
                db_user = User(id=payload.external_id, display_name=payload.display_name)
                db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
            
        return {"id": db_user.id, "external_id": db_user.external_id, "display_name": db_user.display_name}

    async def register_face(self, external_id: str, file: UploadFile, db: AsyncSession, source: str = "unknown"):
        """
        Registers a face by running blocking tasks in a thread pool
        and using an async DB session.
        """
        # 1. Asynchronously read the file contents
        img_bytes = await file.read()

        # 2. Run CPU-heavy image processing in a thread pool
        def _process_image():
            img_rgb = load_image_rgb(img_bytes)
            return extract_embedding(img_rgb)
        
        emb = await run_in_threadpool(_process_image)
        external_id = int(external_id) 
        # 3. Asynchronously query the database
        result = await db.execute(select(User).filter(User.id == external_id))
        user = result.scalars().first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found. Create the user first.")

        db_face = UserFace(user_id=user.id, embedding=emb.tolist(), source=source)
        db.add(db_face)
        await db.commit()
        await db.refresh(db_face)

        return {"status": "registered", "user_id": user.id, "face_id": db_face.id}

    async def verify_face(self, external_id: str, file: UploadFile, db: AsyncSession):
        """
        Verifies a face using the non-blocking pattern and returns user name.
        """
        img_bytes = await file.read()

        def _process_image():
            img_rgb = load_image_rgb(img_bytes)
            return extract_embedding(img_rgb)
        
        probe_embedding = await run_in_threadpool(_process_image)
        try:
            external_id_int = int(external_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user id. Must be an integer.")

        # Fetch user
        user_result = await db.execute(select(User).filter(User.id == external_id_int))
        user = user_result.scalars().first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found.")

        # Asynchronously fetch user faces
        result = await db.execute(select(UserFace).join(User).filter(User.id == external_id_int))
        faces = result.scalars().all()
        if not faces:
            raise HTTPException(status_code=404, detail="No reference faces found for this user.")

        # Distance calculation is CPU-bound, run in threadpool
        def _calculate_distances():
            dists = [cosine_distance(probe_embedding, np.array(face.embedding, dtype=np.float32)) for face in faces]
            return min(dists)

        best_distance = await run_in_threadpool(_calculate_distances)
        threshold = 0.42
        return VerifyOut(
                match=best_distance <= threshold,
                # distance=best_distance,
                threshold=threshold,
                user_name=user.name
            )

    async def identify_face(self, file: UploadFile, db: AsyncSession):
        """
        Identifies a face.
        NOTE: This approach does NOT scale. For production, use a vector database
        or a library like FAISS instead of querying all faces.
        """
        img_bytes = await file.read()

        def _process_image():
            img_rgb = load_image_rgb(img_bytes)
            return extract_embedding(img_rgb)
            
        probe_embedding = await run_in_threadpool(_process_image)
        
        # Fetching all faces is a major scalability bottleneck!
        result = await db.execute(select(UserFace))
        all_faces = result.scalars().all()

        # Fetch all users referenced by faces
        user_ids = {face.user_id for face in all_faces}
        users_result = await db.execute(select(User).filter(User.id.in_(user_ids)))
        users = users_result.scalars().all()
        user_map = {user.id: user for user in users}

        def _find_candidates():
            candidates = []
            threshold = 0.42
            for face in all_faces:
                dist = cosine_distance(probe_embedding, np.array(face.embedding, dtype=np.float32))
                if dist <= threshold:
                    user = user_map.get(face.user_id)
                    external_id = user.external_id if user and hasattr(user, "external_id") else None
                    display_name = user.name if user and hasattr(user, "name") else None
                    similarity = 1 - dist
                    match_percentage = round(similarity * 100, 2)
                    candidates.append(IdentifyCandidate(
                        user_id=face.user_id,
                        external_id=external_id,
                        display_name=display_name,
                        distance=dist,
                        match_percentage=match_percentage
                    ))
            candidates.sort(key=lambda x: x.distance)
            return candidates

        candidates = await run_in_threadpool(_find_candidates)
        from app.db.models.identification_log import IdentificationLog
        best_candidate = candidates[0] if candidates else None
        # Log only if a candidate is found, else log with nulls
        if best_candidate:
            log = IdentificationLog(
                user_id=best_candidate.user_id,
                name=best_candidate.display_name,
                distance=best_candidate.distance
            )
        # else:
        #     log = IdentificationLog(
        #         user_id=None,
        #         name=None,
        #         distance=None
        #     )
        db.add(log)
        await db.commit()
        return IdentifyOut(candidate=best_candidate)
