"""
WebSocket endpoints for real-time audio streaming
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import Dict, List
import json
import base64
import asyncio
import os
import time
from uuid import UUID

from app.database import get_db
from app.models.conversation import Conversation, Message
from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.llm import LLMEngine, PersonalityManager
from app.core.emotion import EmotionDetector

router = APIRouter(prefix="/ws", tags=["websocket"])

# Active WebSocket connections
active_connections: Dict[str, WebSocket] = {}

# Engines (singleton pattern)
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


class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        print(f"📡 WebSocket connected: {client_id}")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            print(f"🔌 WebSocket disconnected: {client_id}")
    
    async def send_message(self, client_id: str, message: dict):
        """Send message to specific client"""
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        for connection in self.active_connections.values():
            await connection.send_json(message)


manager = ConnectionManager()


@router.websocket("/conversation/{conversation_id}")
async def websocket_conversation(
    websocket: WebSocket,
    conversation_id: str,
):
    """
    WebSocket endpoint for real-time conversation
    
    Message format:
    - Client -> Server:
      {
        "type": "audio" | "text" | "control",
        "data": base64_audio | text_message,
        "metadata": {...}
      }
    
    - Server -> Client:
      {
        "type": "transcription" | "response" | "audio" | "emotion" | "error" | "status",
        "data": {...}
      }
    """
    client_id = f"conv_{conversation_id}_{int(time.time())}"
    
    await manager.connect(websocket, client_id)
    
    # Get database session (we need to handle this differently in WebSocket)
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
        # Verify conversation exists (convert string UUID to UUID object)
        from uuid import UUID
        try:
            conv_uuid = UUID(conversation_id)
        except ValueError:
            await manager.send_message(client_id, {
                "type": "error",
                "data": {"message": "Invalid conversation ID format"}
            })
            await websocket.close()
            return
        
        conversation = db.query(Conversation).filter_by(id=conv_uuid).first()
        if not conversation:
            await manager.send_message(client_id, {
                "type": "error",
                "data": {"message": "Conversation not found"}
            })
            await websocket.close()
            return
        
        # Send welcome message
        await manager.send_message(client_id, {
            "type": "status",
            "data": {
                "message": "Connected to Echo Chamber",
                "conversation_id": conversation_id,
                "personality": conversation.personality_name
            }
        })
        
        # Get engines
        asr, tts, llm, emotion = get_engines()
        personality = pm.get_personality(conversation.personality_name or "assistant")
        
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get("type")
            
            if message_type == "text":
                # Handle text message
                user_text = data.get("data")
                voice_id = data.get("voice_id")  # Optional voice selection
                
                # Save user message
                user_msg = Message(
                    conversation_id=conv_uuid,
                    speaker_type="user",
                    text_content=user_text
                )
                db.add(user_msg)
                db.commit()
                
                # Send acknowledgment
                await manager.send_message(client_id, {
                    "type": "status",
                    "data": {"message": "Processing..."}
                })
                
                # Generate AI response
                ai_response = llm.generate_response(user_text, personality)
                
                # Send text response
                await manager.send_message(client_id, {
                    "type": "response",
                    "data": {
                        "text": ai_response,
                        "personality": conversation.personality_name
                    }
                })
                
                # Synthesize audio with optional voice selection
                audio_dir = f"../data/audio/conversations/{conversation_id}"
                os.makedirs(audio_dir, exist_ok=True)
                audio_path = f"{audio_dir}/ws_response_{int(time.time())}.mp3"
                
                # Use selected voice if provided
                voice_name = None
                if voice_id:
                    # Get voice from database
                    from app.models.voice import Voice
                    voice = db.query(Voice).filter_by(id=UUID(voice_id)).first()
                    if voice:
                        voice_name = voice.name
                
                tts.synthesize(ai_response, audio_path, voice_name=voice_name)
                
                # Read audio file and send as base64
                with open(audio_path, "rb") as f:
                    audio_data = base64.b64encode(f.read()).decode('utf-8')
                
                await manager.send_message(client_id, {
                    "type": "audio",
                    "data": {
                        "audio_base64": audio_data,
                        "format": "mp3"
                    }
                })
                
                # Save AI message
                ai_msg = Message(
                    conversation_id=conv_uuid,
                    speaker_type="ai",
                    personality_name=conversation.personality_name,
                    text_content=ai_response,
                    audio_path=audio_path
                )
                db.add(ai_msg)
                db.commit()
            
            elif message_type == "audio":
                # Handle audio message
                audio_base64 = data.get("data")
                
                # Decode base64 audio
                audio_bytes = base64.b64decode(audio_base64)
                
                # Save audio file
                audio_dir = f"../data/audio/conversations/{conversation_id}"
                os.makedirs(audio_dir, exist_ok=True)
                input_audio_path = f"{audio_dir}/ws_input_{int(time.time())}.wav"
                
                with open(input_audio_path, "wb") as f:
                    f.write(audio_bytes)
                
                # Send status
                await manager.send_message(client_id, {
                    "type": "status",
                    "data": {"message": "Transcribing..."}
                })
                
                # Transcribe
                result = asr.transcribe(input_audio_path)
                if not result['success']:
                    await manager.send_message(client_id, {
                        "type": "error",
                        "data": {"message": "Transcription failed"}
                    })
                    continue
                
                user_text = result['text']
                
                # Send transcription
                await manager.send_message(client_id, {
                    "type": "transcription",
                    "data": {"text": user_text}
                })
                
                # Detect emotion
                detected_emotion, confidence = emotion.detect_emotion(input_audio_path)
                
                await manager.send_message(client_id, {
                    "type": "emotion",
                    "data": {
                        "emotion": detected_emotion,
                        "confidence": float(confidence)
                    }
                })
                
                # Save user message
                user_msg = Message(
                    conversation_id=conv_uuid,
                    speaker_type="user",
                    text_content=user_text,
                    audio_path=input_audio_path,
                    emotion=detected_emotion,
                    confidence=int(confidence * 100)
                )
                db.add(user_msg)
                db.commit()
                
                # Generate AI response
                await manager.send_message(client_id, {
                    "type": "status",
                    "data": {"message": "Thinking..."}
                })
                
                ai_response = llm.generate_response(user_text, personality, detected_emotion)
                
                await manager.send_message(client_id, {
                    "type": "response",
                    "data": {
                        "text": ai_response,
                        "personality": conversation.personality_name
                    }
                })
                
                # Synthesize audio with optional voice selection
                voice_id = data.get("voice_id")  # Optional voice selection
                voice_name = None
                if voice_id:
                    # Get voice from database
                    from app.models.voice import Voice
                    voice = db.query(Voice).filter_by(id=UUID(voice_id)).first()
                    if voice:
                        voice_name = voice.name
                
                audio_path = f"{audio_dir}/ws_response_{int(time.time())}.mp3"
                tts.synthesize(ai_response, audio_path, voice_name=voice_name)
                
                # Send audio
                with open(audio_path, "rb") as f:
                    audio_data = base64.b64encode(f.read()).decode('utf-8')
                
                await manager.send_message(client_id, {
                    "type": "audio",
                    "data": {
                        "audio_base64": audio_data,
                        "format": "mp3"
                    }
                })
                
                # Save AI message
                ai_msg = Message(
                    conversation_id=conv_uuid,
                    speaker_type="ai",
                    personality_name=conversation.personality_name,
                    text_content=ai_response,
                    audio_path=audio_path
                )
                db.add(ai_msg)
                db.commit()
            
            elif message_type == "control":
                # Handle control messages (ping, close, etc.)
                control_action = data.get("data", {}).get("action")
                
                if control_action == "ping":
                    await manager.send_message(client_id, {
                        "type": "control",
                        "data": {"action": "pong"}
                    })
                elif control_action == "close":
                    break
            
            else:
                await manager.send_message(client_id, {
                    "type": "error",
                    "data": {"message": f"Unknown message type: {message_type}"}
                })
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        print(f"🔌 Client disconnected: {client_id}")
    
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        await manager.send_message(client_id, {
            "type": "error",
            "data": {"message": str(e)}
        })
        manager.disconnect(client_id)
    
    finally:
        db.close()


@router.websocket("/debug")
async def websocket_debug(websocket: WebSocket):
    """Debug WebSocket endpoint for testing"""
    await websocket.accept()
    
    try:
        await websocket.send_json({
            "type": "status",
            "data": {"message": "WebSocket connection established"}
        })
        
        while True:
            data = await websocket.receive_json()
            
            # Echo back
            await websocket.send_json({
                "type": "echo",
                "data": data
            })
    
    except WebSocketDisconnect:
        print("Debug WebSocket disconnected")
