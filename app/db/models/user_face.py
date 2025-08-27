from sqlalchemy import Column, BigInteger, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.models.base import Base
from pgvector.sqlalchemy import Vector

class UserFace(Base):
    __tablename__ = "user_faces"
    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    embedding = Column(Vector(512), nullable=False)
    source = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
