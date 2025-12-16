from sqlalchemy import Column, BigInteger, Integer, String, DateTime
from app.db.models.base import Base
from pgvector.sqlalchemy import Vector

class UserMapProfile(Base):
    __tablename__ = "user_map_profile"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    source = Column(String, nullable=True)
    face_vector = Column(Vector(512))
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
