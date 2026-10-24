"""
Test cases for Personality API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_list_personalities_empty():
    """Test listing personalities when none exist"""
    response = client.get("/api/v1/personalities/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_personality():
    """Test creating a new personality"""
    personality_data = {
        "key": "test_robot",
        "name": "Test Robot",
        "description": "A friendly test robot",
        "traits": "helpful, accurate, friendly",
        "speaking_style": "Professional but warm",
        "background": "AI testing assistant"
    }
    
    response = client.post("/api/v1/personalities/", json=personality_data)
    assert response.status_code == 200
    data = response.json()
    
    assert data["key"] == personality_data["key"]
    assert data["name"] == personality_data["name"]
    assert data["description"] == personality_data["description"]
    assert "id" in data
    assert "created_at" in data


def test_create_personality_missing_required_fields():
    """Test creating personality with missing required fields"""
    personality_data = {
        "name": "Incomplete Robot"
        # Missing required 'key' field
    }
    
    response = client.post("/api/v1/personalities/", json=personality_data)
    assert response.status_code == 422  # Validation error


def test_get_personality():
    """Test retrieving a specific personality"""
    # First create a personality
    personality_data = {
        "key": "get_test_robot",
        "name": "Get Test Robot",
        "description": "Test personality for GET endpoint",
        "traits": "reliable, consistent",
        "speaking_style": "Clear and concise",
        "background": "Testing specialist"
    }
    
    create_response = client.post("/api/v1/personalities/", json=personality_data)
    created_id = create_response.json()["id"]
    
    # Now retrieve it
    response = client.get(f"/api/v1/personalities/{created_id}")
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == created_id
    assert data["key"] == personality_data["key"]
    assert data["name"] == personality_data["name"]


def test_get_nonexistent_personality():
    """Test retrieving a personality that doesn't exist"""
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/v1/personalities/{fake_id}")
    assert response.status_code == 404


def test_update_personality():
    """Test updating a personality"""
    # First create
    personality_data = {
        "key": "update_test_robot",
        "name": "Update Test Robot",
        "description": "Original description",
        "traits": "original",
        "speaking_style": "Original style",
        "background": "Original background"
    }
    
    create_response = client.post("/api/v1/personalities/", json=personality_data)
    created_id = create_response.json()["id"]
    
    # Now update
    update_data = {
        "name": "Updated Robot",
        "description": "Updated description",
        "traits": "updated, improved"
    }
    
    response = client.put(f"/api/v1/personalities/{created_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == update_data["name"]
    assert data["description"] == update_data["description"]
    assert data["traits"] == update_data["traits"]


def test_delete_personality():
    """Test deleting a personality"""
    # First create
    personality_data = {
        "key": "delete_test_robot",
        "name": "Delete Test Robot",
        "description": "Will be deleted",
        "traits": "temporary",
        "speaking_style": "Brief",
        "background": "Temporary test"
    }
    
    create_response = client.post("/api/v1/personalities/", json=personality_data)
    created_id = create_response.json()["id"]
    
    # Now delete
    response = client.delete(f"/api/v1/personalities/{created_id}")
    assert response.status_code == 200
    assert "message" in response.json()
    
    # Verify it's gone
    get_response = client.get(f"/api/v1/personalities/{created_id}")
    assert get_response.status_code == 404


def test_list_personalities_after_creating():
    """Test that created personalities appear in list"""
    # Create a personality
    personality_data = {
        "key": "list_test_robot",
        "name": "List Test Robot",
        "description": "Should appear in list",
        "traits": "visible",
        "speaking_style": "Listed",
        "background": "List test"
    }
    
    client.post("/api/v1/personalities/", json=personality_data)
    
    # List all personalities
    response = client.get("/api/v1/personalities/")
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    assert len(data) > 0
    
    # Check if our personality is in the list
    keys = [p["key"] for p in data]
    assert "list_test_robot" in keys


def test_create_duplicate_key():
    """Test that creating personality with duplicate key fails"""
    personality_data = {
        "key": "duplicate_robot",
        "name": "Duplicate Robot",
        "description": "First one",
        "traits": "original",
        "speaking_style": "First",
        "background": "Original"
    }
    
    # First creation should succeed
    response1 = client.post("/api/v1/personalities/", json=personality_data)
    assert response1.status_code == 200
    
    # Second creation with same key should fail
    personality_data["name"] = "Duplicate Robot 2"
    personality_data["description"] = "Second one"
    
    response2 = client.post("/api/v1/personalities/", json=personality_data)
    # Should return 400 or 409 (conflict) or similar
    assert response2.status_code in [400, 409, 500]  # DB constraint violation


def test_update_nonexistent_personality():
    """Test updating a personality that doesn't exist"""
    fake_id = "00000000-0000-0000-0000-000000000000"
    update_data = {
        "name": "Updated Name",
        "description": "Updated description"
    }
    
    response = client.put(f"/api/v1/personalities/{fake_id}", json=update_data)
    assert response.status_code == 404


def test_delete_nonexistent_personality():
    """Test deleting a personality that doesn't exist"""
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.delete(f"/api/v1/personalities/{fake_id}")
    assert response.status_code == 404
