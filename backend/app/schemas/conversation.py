"""
Pydantic schemas for conversations
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class MessageCreate(BaseModel):
    """Schema for creating a message"""
    speaker_type: str = Field(..., description="'user' or 'ai'")
    text_content: str = Field(..., min_length=1)
    personality_name: Optional[str] = None
    audio_path: Optional[str] = None
    emotion: Optional[str] = None
    confidence: Optional[int] = None


class MessageResponse(MessageCreate):
    """Schema for message response"""
    id: UUID
    conversation_id: UUID
    timestamp: datetime
    
    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    """Schema for creating a conversation"""
    title: Optional[str] = None
    personality_name: str = "assistant"
    mode: str = "single"


class ConversationResponse(BaseModel):
    """Schema for conversation response"""
    id: UUID
    user_id: UUID
    title: Optional[str]
    personality_name: Optional[str]
    mode: str
    started_at: datetime
    ended_at: Optional[datetime]
    message_count: Optional[int] = 0
    
    class Config:
        from_attributes = True


class ConversationDetail(ConversationResponse):
    """Schema for detailed conversation with messages"""
    messages: List[MessageResponse] = []
