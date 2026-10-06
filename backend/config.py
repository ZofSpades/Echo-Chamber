"""
Configuration management for Echo Chamber
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "EchoChamber"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/echo_chamber"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API Keys
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    
    # Models
    WHISPER_MODEL_SIZE: str = "medium"
    TTS_MODEL: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    EMOTION_MODEL: str = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
    
    # Paths
    MODELS_DIR: str = "../models"
    DATA_DIR: str = "../data"
    AUDIO_DIR: str = "../data/audio"
    
    # Audio Settings
    SAMPLE_RATE: int = 16000
    AUDIO_FORMAT: str = "wav"
    MAX_AUDIO_LENGTH: int = 300
    
    # Performance
    USE_GPU: bool = True
    BATCH_SIZE: int = 8
    MAX_WORKERS: int = 4
    
    # Security
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Ensure directories exist
def setup_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        settings.MODELS_DIR,
        settings.DATA_DIR,
        settings.AUDIO_DIR,
        f"{settings.AUDIO_DIR}/recordings",
        f"{settings.AUDIO_DIR}/generated",
        f"{settings.AUDIO_DIR}/voice_samples",
        f"{settings.DATA_DIR}/personalities",
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Directory ready: {directory}")


if __name__ == "__main__":
    setup_directories()
