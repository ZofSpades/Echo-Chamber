"""
Conversation and Message models
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

from app.models import Base


class Conversation(Base):
    """Conversation model"""
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(200))
    personality_name = Column(String(50))
    mode = Column(String(50), default="single")  # single, debate, therapy, etc.
    meta = Column(Text, default="{}")  # JSON string for SQLite
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    
    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation {self.id}>"


class Message(Base):
    """Message model"""
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    speaker_type = Column(String(20), nullable=False)  # 'user' or 'ai'
    personality_name = Column(String(50), nullable=True)
    text_content = Column(Text, nullable=False)
    audio_path = Column(String(500), nullable=True)
    emotion = Column(String(20), nullable=True)
    confidence = Column(Integer, nullable=True)
    meta = Column(Text, default="{}")  # JSON string for SQLite
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message {self.id} by {self.speaker_type}>"
