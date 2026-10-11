"""
Test Echo Chamber REST API
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    """Test the Echo Chamber API"""
    
    print("🧪 Testing Echo Chamber REST API\n")
    print("="*60)
    
    # 1. Health check
    print("\n1️⃣ Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    
    # 2. List personalities
    print("\n2️⃣ List Personalities...")
    response = requests.get(f"{BASE_URL}/api/v1/personalities")
    personalities = response.json()
    print(f"   Found {len(personalities)} personalities:")
    for p in personalities:
        print(f"   - {p['name']} ({p['key']}): {p['style']}")
    
    # 3. Create conversation
    print("\n3️⃣ Create Conversation...")
    conv_data = {
        "title": "Test Debate",
        "personality_name": "philosopher",
        "mode": "single"
    }
    response = requests.post(f"{BASE_URL}/api/v1/conversations/", json=conv_data)
    conversation = response.json()
    conv_id = conversation['id']
    print(f"   Created conversation: {conv_id}")
    print(f"   Title: {conversation['title']}")
    print(f"   Personality: {conversation['personality_name']}")
    
    # 4. Send message and get response
    print("\n4️⃣ Send Message and Get AI Response...")
    user_message = "What is the meaning of life?"
    response = requests.post(
        f"{BASE_URL}/api/v1/conversations/{conv_id}/respond",
        params={"user_message": user_message}
    )
    result = response.json()
    
    print(f"   User: {user_message}")
    print(f"   AI: {result['ai_response']}")
    print(f"   Audio: {result['audio_path']}")
    
    # 5. Get conversation with messages
    print("\n5️⃣ Get Conversation History...")
    response = requests.get(f"{BASE_URL}/api/v1/conversations/{conv_id}")
    conv_detail = response.json()
    
    print(f"   Messages: {len(conv_detail['messages'])}")
    for msg in conv_detail['messages']:
        speaker = "👤 User" if msg['speaker_type'] == 'user' else f"🤖 {msg['personality_name']}"
        print(f"   {speaker}: {msg['text_content'][:60]}...")
    
    # 6. List all conversations
    print("\n6️⃣ List All Conversations...")
    response = requests.get(f"{BASE_URL}/api/v1/conversations/")
    conversations = response.json()
    print(f"   Total conversations: {len(conversations)}")
    for conv in conversations:
        print(f"   - {conv['title']} ({conv['mode']}) - {conv['message_count']} messages")
    
    print("\n" + "="*60)
    print("✅ All API tests passed!")


if __name__ == "__main__":
    try:
        test_api()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
