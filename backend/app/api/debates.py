"""
Debate API endpoints
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import asyncio
from datetime import datetime

from app.core.debate import DebateManager

router = APIRouter(prefix="/debates", tags=["debates"])


class DebateRequest(BaseModel):
    """Request model for creating a debate"""
    topic: str
    personality_names: List[str]
    rounds: int = 3


class DebateResponse(BaseModel):
    """Response model for debate result"""
    topic: str
    participants: List[str]
    rounds: int
    transcript: List[dict]
    created_at: str


class DebateStreamRequest(BaseModel):
    """Request model for streaming debate"""
    topic: str
    personality_names: List[str]
    rounds: int = 3


# Global debate manager instance
debate_manager = DebateManager()


@router.post("/create", response_model=DebateResponse)
async def create_debate(request: DebateRequest):
    """
    Create a new debate between AI personalities
    
    Args:
        request: DebateRequest with topic, personalities, and rounds
        
    Returns:
        Complete debate transcript
    """
    # Validate personalities
    if len(request.personality_names) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 personalities required for a debate"
        )
    
    if len(request.personality_names) > 5:
        raise HTTPException(
            status_code=400,
            detail="Maximum 5 personalities allowed in a debate"
        )
    
    if request.rounds < 1 or request.rounds > 10:
        raise HTTPException(
            status_code=400,
            detail="Rounds must be between 1 and 10"
        )
    
    # Create debate (run in executor to avoid blocking)
    loop = asyncio.get_event_loop()
    transcript = await loop.run_in_executor(
        None,
        debate_manager.create_debate,
        request.topic,
        request.personality_names,
        request.rounds
    )
    
    if not transcript:
        raise HTTPException(
            status_code=400,
            detail="Failed to create debate. Check personality names."
        )
    
    # Build response
    participants = list(set(entry['speaker'] for entry in transcript))
    
    return DebateResponse(
        topic=request.topic,
        participants=participants,
        rounds=request.rounds,
        transcript=transcript,
        created_at=datetime.now().isoformat()
    )


@router.get("/history", response_model=List[dict])
async def get_debate_history(limit: int = 10):
    """
    Get recent debate history
    
    Args:
        limit: Maximum number of debates to return
        
    Returns:
        List of recent debates (without full transcripts)
    """
    history = debate_manager.debate_history[-limit:]
    
    return [
        {
            "topic": d["topic"],
            "participants": d["participants"],
            "rounds": d["rounds"],
            "timestamp": d["timestamp"]
        }
        for d in reversed(history)
    ]


@router.get("/personalities", response_model=List[dict])
async def get_available_personalities():
    """
    Get list of available personalities for debates
    
    Returns:
        List of personality information
    """
    personalities = []
    
    for key, personality in debate_manager.personality_manager.personalities.items():
        personalities.append({
            "key": key,
            "name": personality["name"],
            "description": personality.get("system_prompt", "")[:100] + "...",
            "traits": personality.get("traits", [])
        })
    
    return personalities
