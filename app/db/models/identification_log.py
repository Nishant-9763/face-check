from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.models.base import Base

class IdentificationLog(Base):
    __tablename__ = "identification_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String, nullable=True)
    distance = Column(Float, nullable=True)
    identified_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", backref="identification_logs")
