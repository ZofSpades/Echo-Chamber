"""
Voice Library API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import os
import librosa
import soundfile as sf
import numpy as np

from app.database import get_db
from app.models.voice import Voice
from app.models.user import User

router = APIRouter(prefix="/voices", tags=["voices"])


def analyze_voice(audio_path: str) -> dict:
    """
    Analyze voice characteristics from audio file
    
    Returns:
        dict with pitch, tempo, energy, duration
    """
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=16000)
        
        # Duration
        duration = librosa.get_duration(y=y, sr=sr)
        
        # Pitch (fundamental frequency)
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        avg_pitch = np.mean(pitch_values) if pitch_values else 0
        
        # Tempo (beats per minute)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        
        # Energy (RMS)
        rms = librosa.feature.rms(y=y)[0]
        avg_energy = np.mean(rms)
        
        # Speaking rate (zero crossing rate as proxy)
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        avg_zcr = np.mean(zcr)
        
        return {
            "duration": float(duration),
            "pitch": float(avg_pitch),
            "tempo": float(tempo),
            "energy": float(avg_energy),
            "speaking_rate": float(avg_zcr),
            "sample_rate": sr
        }
        
    except Exception as e:
        print(f"Error analyzing voice: {e}")
        return {
            "duration": 0,
            "pitch": 0,
            "tempo": 0,
            "energy": 0,
            "speaking_rate": 0,
            "sample_rate": 16000
        }


@router.post("/", response_model=dict)
async def upload_voice(
    audio_file: UploadFile = File(...),
    name: str = "",
    description: str = "",
    language: str = "en",
    gender: str = "",
    db: Session = Depends(get_db)
):
    """
    Upload a voice sample
    
    Args:
        audio_file: Audio file (WAV, MP3, etc.)
        name: Voice name (default: filename)
        description: Optional description
        language: Language code (default: en)
        gender: Optional gender (male/female/other)
    
    Returns:
        Voice profile with analysis
    """
    # Use filename as name if not provided
    if not name:
        name = os.path.splitext(audio_file.filename)[0]
    
    # Get or create default user
    user = db.query(User).filter_by(username="default").first()
    if not user:
        user = User(username="default", email="default@echochamber.local")
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Save audio file
    audio_dir = "../data/audio/voices"
    os.makedirs(audio_dir, exist_ok=True)
    
    # Generate unique filename
    import time
    file_ext = os.path.splitext(audio_file.filename)[1]
    audio_filename = f"voice_{user.id}_{int(time.time())}{file_ext}"
    audio_path = os.path.join(audio_dir, audio_filename)
    
    # Write file
    with open(audio_path, "wb") as f:
        content = await audio_file.read()
        f.write(content)
    
    # Analyze voice
    analysis = analyze_voice(audio_path)
    
    # Create voice record
    voice = Voice(
        user_id=user.id,
        name=name,
        description=description,
        reference_audio_path=audio_path,
        language=language,
        gender=gender,
        tags=f"pitch:{int(analysis['pitch'])},tempo:{int(analysis['tempo'])}"
    )
    
    db.add(voice)
    db.commit()
    db.refresh(voice)
    
    return {
        "id": str(voice.id),
        "name": voice.name,
        "description": voice.description,
        "audio_path": voice.reference_audio_path,
        "language": voice.language,
        "gender": voice.gender,
        "analysis": analysis,
        "created_at": voice.created_at.isoformat()
    }


@router.get("/", response_model=List[dict])
async def list_voices(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all voices"""
    voices = db.query(Voice).offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(v.id),
            "name": v.name,
            "description": v.description,
            "language": v.language,
            "gender": v.gender,
            "tags": v.tags,
            "created_at": v.created_at.isoformat()
        }
        for v in voices
    ]


@router.get("/{voice_id}", response_model=dict)
async def get_voice(
    voice_id: UUID,
    db: Session = Depends(get_db)
):
    """Get voice by ID"""
    voice = db.query(Voice).filter_by(id=voice_id).first()
    
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    
    # Re-analyze if needed
    analysis = {}
    if os.path.exists(voice.reference_audio_path):
        analysis = analyze_voice(voice.reference_audio_path)
    
    return {
        "id": str(voice.id),
        "name": voice.name,
        "description": voice.description,
        "audio_path": voice.reference_audio_path,
        "language": voice.language,
        "gender": voice.gender,
        "tags": voice.tags,
        "analysis": analysis,
        "created_at": voice.created_at.isoformat()
    }


@router.delete("/{voice_id}")
async def delete_voice(
    voice_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a voice"""
    voice = db.query(Voice).filter_by(id=voice_id).first()
    
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    
    # Delete audio file
    if os.path.exists(voice.reference_audio_path):
        os.remove(voice.reference_audio_path)
    
    # Delete from database
    db.delete(voice)
    db.commit()
    
    return {"message": "Voice deleted successfully"}


@router.get("/{voice_id}/preview")
async def preview_voice(
    voice_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get preview audio for a voice
    
    Returns the actual audio file for playback
    """
    voice = db.query(Voice).filter_by(id=voice_id).first()
    
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    
    if not os.path.exists(voice.reference_audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    # Determine media type based on file extension
    ext = os.path.splitext(voice.reference_audio_path)[1].lower()
    media_type_map = {
        '.mp3': 'audio/mpeg',
        '.wav': 'audio/wav',
        '.ogg': 'audio/ogg',
        '.webm': 'audio/webm',
        '.m4a': 'audio/mp4',
        '.flac': 'audio/flac'
    }
    media_type = media_type_map.get(ext, 'audio/mpeg')
    
    return FileResponse(
        voice.reference_audio_path,
        media_type=media_type,
        filename=f"{voice.name}{ext}"
    )
