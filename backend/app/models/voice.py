"""
Voice model for voice library
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

from app.models import Base


class Voice(Base):
    """Voice model for voice library"""
    __tablename__ = "voices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    reference_audio_path = Column(String(500), nullable=False)
    model_path = Column(String(500), nullable=True)
    tags = Column(String(500), default="")  # Comma-separated tags for SQLite
    is_public = Column(Boolean, default=False)
    language = Column(String(10), default="en")
    gender = Column(String(20), nullable=True)
    age_range = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Voice {self.name}>"
