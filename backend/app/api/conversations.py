"""
Conversation API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import os
import time

from app.database import get_db
from app.schemas.conversation import (
    ConversationCreate, 
    ConversationResponse,
    ConversationDetail,
    MessageCreate,
    MessageResponse
)
from app.models.conversation import Conversation, Message
from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.llm import LLMEngine, PersonalityManager
from app.core.emotion import EmotionDetector

router = APIRouter(prefix="/conversations", tags=["conversations"])

# Initialize components (singleton pattern would be better in production)
asr_engine = None
tts_engine = None
llm_engine = None
pm = PersonalityManager()
emotion_detector = None


def get_engines():
    """Lazy load engines"""
    global asr_engine, tts_engine, llm_engine, emotion_detector
    
    if asr_engine is None:
        asr_engine = ASREngine(model_size="base")
    if tts_engine is None:
        tts_engine = TTSEngine()
    if llm_engine is None:
        llm_engine = LLMEngine(provider="mock")
    if emotion_detector is None:
        emotion_detector = EmotionDetector()
    
    return asr_engine, tts_engine, llm_engine, emotion_detector


@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation"""
    # For now, use a default user (in production, get from auth)
    from app.models.user import User
    
    # Get or create default user
    user = db.query(User).filter_by(username="default").first()
    if not user:
        user = User(username="default", email="default@echochamber.local")
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create conversation
    db_conversation = Conversation(
        user_id=user.id,
        title=conversation.title or f"Chat with {conversation.personality_name}",
        personality_name=conversation.personality_name,
        mode=conversation.mode
    )
    
    db.add(db_conversation)
    db.commit()
    db.refresh(db_conversation)
    
    return db_conversation


@router.get("/", response_model=List[ConversationResponse])
async def list_conversations(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """List all conversations"""
    conversations = db.query(Conversation).offset(skip).limit(limit).all()
    
    # Add message count
    for conv in conversations:
        conv.message_count = len(conv.messages)
    
    return conversations


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """Get conversation by ID with all messages"""
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return conversation


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def add_message(
    conversation_id: UUID,
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    """Add a message to conversation"""
    # Check conversation exists
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Create message
    db_message = Message(
        conversation_id=conversation_id,
        speaker_type=message.speaker_type,
        text_content=message.text_content,
        personality_name=message.personality_name,
        audio_path=message.audio_path,
        emotion=message.emotion,
        confidence=message.confidence
    )
    
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    return db_message


@router.post("/{conversation_id}/respond")
async def generate_response(
    conversation_id: UUID,
    user_message: str,
    db: Session = Depends(get_db)
):
    """
    Generate AI response to user message
    
    Full pipeline: User text → LLM → TTS → Audio
    """
    # Get conversation
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get engines
    _, tts, llm, _ = get_engines()
    
    # Get personality
    personality = pm.get_personality(conversation.personality_name or "assistant")
    
    # Save user message
    user_msg = Message(
        conversation_id=conversation_id,
        speaker_type="user",
        text_content=user_message
    )
    db.add(user_msg)
    
    # Generate AI response
    ai_response = llm.generate_response(user_message, personality)
    
    # Synthesize audio
    audio_dir = f"../data/audio/conversations/{conversation_id}"
    os.makedirs(audio_dir, exist_ok=True)
    
    audio_path = f"{audio_dir}/ai_response_{user_msg.id}.mp3"
    tts.synthesize(ai_response, audio_path)
    
    # Save AI message
    ai_msg = Message(
        conversation_id=conversation_id,
        speaker_type="ai",
        personality_name=conversation.personality_name,
        text_content=ai_response,
        audio_path=audio_path
    )
    db.add(ai_msg)
    
    db.commit()
    
    return {
        "user_message_id": str(user_msg.id),
        "ai_message_id": str(ai_msg.id),
        "ai_response": ai_response,
        "audio_path": audio_path
    }


@router.post("/{conversation_id}/transcribe")
async def transcribe_and_respond(
    conversation_id: UUID,
    audio_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Transcribe audio and generate response
    
    Full pipeline: Audio → ASR → LLM → TTS → Audio
    """
    # Get conversation
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get engines
    asr, tts, llm, emotion = get_engines()
    
    # Save uploaded audio
    audio_dir = f"../data/audio/conversations/{conversation_id}"
    os.makedirs(audio_dir, exist_ok=True)
    
    input_audio_path = f"{audio_dir}/user_input_{int(time.time())}.wav"
    
    with open(input_audio_path, "wb") as f:
        content = await audio_file.read()
        f.write(content)
    
    # Transcribe
    result = asr.transcribe(input_audio_path)
    if not result['success']:
        raise HTTPException(status_code=400, detail="Transcription failed")
    
    user_text = result['text']
    
    # Detect emotion
    detected_emotion, confidence = emotion.detect_emotion(input_audio_path)
    
    # Save user message
    user_msg = Message(
        conversation_id=conversation_id,
        speaker_type="user",
        text_content=user_text,
        audio_path=input_audio_path,
        emotion=detected_emotion,
        confidence=int(confidence * 100)
    )
    db.add(user_msg)
    
    # Generate AI response (same as above)
    personality = pm.get_personality(conversation.personality_name or "assistant")
    ai_response = llm.generate_response(user_text, personality, detected_emotion)
    
    # Synthesize
    audio_path = f"{audio_dir}/ai_response_{int(time.time())}.mp3"
    tts.synthesize(ai_response, audio_path)
    
    # Save AI message
    ai_msg = Message(
        conversation_id=conversation_id,
        speaker_type="ai",
        personality_name=conversation.personality_name,
        text_content=ai_response,
        audio_path=audio_path
    )
    db.add(ai_msg)
    
    db.commit()
    
    return {
        "transcription": user_text,
        "emotion": detected_emotion,
        "confidence": confidence,
        "ai_response": ai_response,
        "audio_path": audio_path
    }


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a conversation"""
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    db.delete(conversation)
    db.commit()
    
    return {"message": "Conversation deleted"}
