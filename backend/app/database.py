"""
Database configuration and session management
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

# Create engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    pool_pre_ping=True
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session
    
    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database - create all tables"""
    from app.models import Base
    from app.models.user import User
    from app.models.conversation import Conversation, Message
    from app.models.voice import Voice
    
    print("🗄️  Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database initialized!")


if __name__ == "__main__":
    # Test database connection
    print("Testing database connection...")
    try:
        init_db()
        print("✅ Database test passed!")
    except Exception as e:
        print(f"❌ Database test failed: {e}")
