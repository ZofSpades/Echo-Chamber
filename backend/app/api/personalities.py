"""
Personality Management API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlalchemy.orm import Session
import json

from app.database import get_db
from app.core.llm import PersonalityManager

router = APIRouter(prefix="/personalities", tags=["personalities"])

# Global personality manager
pm = PersonalityManager()


class PersonalityBase(BaseModel):
    """Base personality model"""
    name: str = Field(..., min_length=1, max_length=100)
    traits: List[str] = Field(..., min_items=1, max_items=10)
    style: str = Field(..., min_length=1, max_length=500)
    background: str = Field(..., min_length=1, max_length=1000)


class PersonalityCreate(PersonalityBase):
    """Model for creating a personality"""
    key: str = Field(..., min_length=1, max_length=50, pattern=r'^[a-z_]+$')


class PersonalityUpdate(PersonalityBase):
    """Model for updating a personality"""
    pass


class PersonalityResponse(PersonalityBase):
    """Model for personality response"""
    key: str
    is_default: bool


# Default personalities (read-only)
DEFAULT_KEYS = ["assistant", "future_you", "motivational_coach", "philosopher", "comedian"]


@router.get("/", response_model=List[PersonalityResponse])
async def list_personalities():
    """
    List all available personalities
    
    Returns:
        List of personality configurations
    """
    personalities = []
    
    for key in pm.list_personalities():
        personality = pm.get_personality(key)
        if personality:
            personalities.append({
                "key": key,
                "name": personality["name"],
                "traits": personality["traits"],
                "style": personality["style"],
                "background": personality["background"],
                "is_default": key in DEFAULT_KEYS
            })
    
    return personalities


@router.get("/{key}", response_model=PersonalityResponse)
async def get_personality(key: str):
    """
    Get a specific personality by key
    
    Args:
        key: Personality key (e.g., 'assistant', 'philosopher')
        
    Returns:
        Personality configuration
    """
    personality = pm.get_personality(key)
    
    if not personality:
        raise HTTPException(status_code=404, detail=f"Personality '{key}' not found")
    
    return {
        "key": key,
        "name": personality["name"],
        "traits": personality["traits"],
        "style": personality["style"],
        "background": personality["background"],
        "is_default": key in DEFAULT_KEYS
    }


@router.post("/", response_model=PersonalityResponse, status_code=201)
async def create_personality(personality: PersonalityCreate):
    """
    Create a new custom personality
    
    Args:
        personality: Personality configuration
        
    Returns:
        Created personality
    """
    # Check if key already exists
    if pm.get_personality(personality.key):
        raise HTTPException(
            status_code=400,
            detail=f"Personality with key '{personality.key}' already exists"
        )
    
    # Validate key format (lowercase, underscores only)
    if not personality.key.replace('_', '').isalpha():
        raise HTTPException(
            status_code=400,
            detail="Personality key must contain only lowercase letters and underscores"
        )
    
    # Create personality config
    config = {
        "name": personality.name,
        "traits": personality.traits,
        "style": personality.style,
        "background": personality.background
    }
    
    # Add to personality manager
    pm.add_personality(personality.key, config)
    
    # Save to file for persistence
    pm.save_to_file("../data/custom_personalities.json")
    
    return {
        "key": personality.key,
        "name": personality.name,
        "traits": personality.traits,
        "style": personality.style,
        "background": personality.background,
        "is_default": False
    }


@router.put("/{key}", response_model=PersonalityResponse)
async def update_personality(key: str, personality: PersonalityUpdate):
    """
    Update an existing personality
    
    Args:
        key: Personality key
        personality: Updated personality configuration
        
    Returns:
        Updated personality
    """
    # Check if personality exists
    existing = pm.get_personality(key)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Personality '{key}' not found")
    
    # Cannot update default personalities
    if key in DEFAULT_KEYS:
        raise HTTPException(
            status_code=403,
            detail=f"Cannot update default personality '{key}'. Create a custom one instead."
        )
    
    # Update personality
    config = {
        "name": personality.name,
        "traits": personality.traits,
        "style": personality.style,
        "background": personality.background
    }
    
    pm.add_personality(key, config)
    
    # Save to file
    pm.save_to_file("../data/custom_personalities.json")
    
    return {
        "key": key,
        "name": personality.name,
        "traits": personality.traits,
        "style": personality.style,
        "background": personality.background,
        "is_default": False
    }


@router.delete("/{key}")
async def delete_personality(key: str):
    """
    Delete a custom personality
    
    Args:
        key: Personality key
        
    Returns:
        Success message
    """
    # Check if personality exists
    if not pm.get_personality(key):
        raise HTTPException(status_code=404, detail=f"Personality '{key}' not found")
    
    # Cannot delete default personalities
    if key in DEFAULT_KEYS:
        raise HTTPException(
            status_code=403,
            detail=f"Cannot delete default personality '{key}'"
        )
    
    # Delete from personality manager
    if key in pm.personalities:
        del pm.personalities[key]
        print(f"✓ Deleted personality: {key}")
    
    # Save to file
    pm.save_to_file("../data/custom_personalities.json")
    
    return {"message": f"Personality '{key}' deleted successfully"}


@router.post("/load-custom")
async def load_custom_personalities():
    """
    Load custom personalities from file (called on startup)
    
    Returns:
        Number of custom personalities loaded
    """
    import os
    filepath = "../data/custom_personalities.json"
    
    if not os.path.exists(filepath):
        return {"message": "No custom personalities file found", "count": 0}
    
    try:
        with open(filepath, 'r') as f:
            custom_personalities = json.load(f)
        
        # Add custom personalities (skip defaults)
        count = 0
        for key, config in custom_personalities.items():
            if key not in DEFAULT_KEYS:
                pm.add_personality(key, config)
                count += 1
        
        return {"message": f"Loaded {count} custom personalities", "count": count}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load custom personalities: {str(e)}")
