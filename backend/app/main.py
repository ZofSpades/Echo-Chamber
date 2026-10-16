"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from app.api.conversations import router as conversations_router
from app.api.websocket import router as websocket_router
from app.api.voices import router as voices_router
from app.api.debates import router as debates_router
from app.api.personalities import router as personalities_router

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Voice Personality Swap System - Have conversations with AI in any voice",
    debug=settings.DEBUG,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(conversations_router, prefix="/api/v1")
app.include_router(websocket_router)
app.include_router(voices_router, prefix="/api/v1")
app.include_router(debates_router, prefix="/api/v1")
app.include_router(personalities_router, prefix="/api/v1")

# Mount static files for audio
os.makedirs("../data/audio", exist_ok=True)
app.mount("/audio", StaticFiles(directory="../data/audio"), name="audio")


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("🚀 Echo Chamber API starting up...")
    
    # Initialize database (optional - only if using SQLite or file-based)
    # from app.database import init_db
    # init_db()
    
    # Load custom personalities
    from app.api.personalities import pm
    import os
    filepath = "../data/custom_personalities.json"
    if os.path.exists(filepath):
        pm.load_from_file(filepath)
    
    print("✓ API ready!")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "message": "Welcome to Echo Chamber API 🎙️",
        "endpoints": {
            "docs": "/docs",
            "conversations": "/api/v1/conversations",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "gpu_available": settings.USE_GPU,
        "version": settings.APP_VERSION
    }


@app.get("/api/v1/personalities")
async def list_personalities():
    """List available AI personalities"""
    from app.core.llm import PersonalityManager
    
    pm = PersonalityManager()
    personalities = []
    
    for name in pm.list_personalities():
        p = pm.get_personality(name)
        personalities.append({
            "key": name,
            "name": p["name"],
            "traits": p["traits"],
            "style": p["style"],
            "background": p["background"]
        })
    
    return personalities


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
