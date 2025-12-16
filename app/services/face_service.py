import numpy as np
from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.user import User
from app.db.models.user_face import UserFace
from app.db.models.user_map_profile import UserMapProfile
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

    async def register_face(self, external_id: str, files: dict[str, UploadFile]):
        """
        Generates face embeddings/vectors for multiple files without saving to the database.
        No database connection or user validation is performed.
        """
        print(f"DEBUG: register_face called for external_id={external_id} with files={list(files.keys())}")
        
        # We just pass the external_id through to the response
        response = {
            "status": "processed", 
            "user_id": external_id, 
        }

        # 2. Process each file
        for source, file in files.items():
            print(f"DEBUG: Processing file for source: {source}")
            img_bytes = await file.read()

            # Run CPU-heavy image processing in a thread pool
            def _process_image(bytes_content):
                img_rgb = load_image_rgb(bytes_content)
                return extract_embedding(img_rgb)
            
            emb = await run_in_threadpool(_process_image, img_bytes)
            
            print(f"DEBUG: Generated vector for source {source}: shape={emb.shape}, first_5={emb[:5]}")
            
            response[source] = emb.tolist()
        return response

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

    async def identify_face(self, image: UploadFile, db: AsyncSession):
        """
        Identifies a face by comparing with vectors in user_map_profile.
        """
        img_bytes = await image.read()

        def _process_image():
            img_rgb = load_image_rgb(img_bytes)
            return extract_embedding(img_rgb)
            
        probe_embedding = await run_in_threadpool(_process_image)
        
        # Fetch all profiles from UserMapProfile
        result = await db.execute(select(UserMapProfile))
        all_profiles = result.scalars().all()

        def _find_candidates():
            candidates = []
            threshold = 0.42
            for profile in all_profiles:
                if profile.face_vector is None:
                    continue
                dist = cosine_distance(probe_embedding, np.array(profile.face_vector, dtype=np.float32))
                if dist <= threshold:
                    similarity = 1 - dist
                    match_percentage = round(similarity * 100, 2)
                    candidates.append(IdentifyCandidate(
                        user_id=profile.user_id,
                        external_id=None,
                        display_name=None,
                        distance=dist,
                        match_percentage=match_percentage
                    ))
            candidates.sort(key=lambda x: x.distance)
            return candidates

        candidates = await run_in_threadpool(_find_candidates)
        best_candidate = candidates[0] if candidates else None
        
        return IdentifyOut(candidate=best_candidate)
