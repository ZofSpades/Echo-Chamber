"""
Test Voice Library API
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_voice_api():
    """Test the Voice Library API"""
    
    print("🧪 Testing Voice Library API\n")
    print("="*60)
    
    # 1. Health check
    print("\n1️⃣ Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    
    # 2. Create a test audio file (using existing test audio)
    print("\n2️⃣ Upload Voice Sample...")
    
    # Try to find an existing audio file
    import os
    test_audio_path = "../data/audio/test_voice.mp3"
    
    if not os.path.exists(test_audio_path):
        # Create a simple test audio using gTTS
        print("   Creating test audio file...")
        from gtts import gTTS
        tts = gTTS(text="This is a test voice sample for voice cloning.", lang='en')
        tts.save(test_audio_path)
        print(f"   Created: {test_audio_path}")
    
    # Upload voice
    with open(test_audio_path, 'rb') as f:
        files = {'audio_file': ('test_voice.mp3', f, 'audio/mpeg')}
        
        response = requests.post(
            f"{BASE_URL}/api/v1/voices/",
            files=files,
            params={
                'name': 'Test Voice',
                'description': 'A test voice for demonstration',
                'language': 'en',
                'gender': 'neutral'
            }
        )
    
    if response.status_code == 200:
        voice_data = response.json()
        voice_id = voice_data['id']
        
        print(f"   ✓ Voice uploaded!")
        print(f"   ID: {voice_id}")
        print(f"   Name: {voice_data['name']}")
        print(f"   Duration: {voice_data['analysis']['duration']:.2f}s")
        print(f"   Pitch: {voice_data['analysis']['pitch']:.1f} Hz")
        print(f"   Tempo: {voice_data['analysis']['tempo']:.1f} BPM")
    else:
        print(f"   ✗ Upload failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return
    
    # 3. List all voices
    print("\n3️⃣ List All Voices...")
    response = requests.get(f"{BASE_URL}/api/v1/voices/")
    voices = response.json()
    
    print(f"   Found {len(voices)} voices:")
    for voice in voices:
        print(f"   - {voice['name']} ({voice['language']})")
    
    # 4. Get specific voice
    print("\n4️⃣ Get Voice Details...")
    response = requests.get(f"{BASE_URL}/api/v1/voices/{voice_id}")
    voice_detail = response.json()
    
    print(f"   Name: {voice_detail['name']}")
    print(f"   Description: {voice_detail['description']}")
    print(f"   Analysis:")
    for key, value in voice_detail['analysis'].items():
        print(f"     - {key}: {value}")
    
    # 5. Get voice preview
    print("\n5️⃣ Get Voice Preview...")
    response = requests.get(f"{BASE_URL}/api/v1/voices/{voice_id}/preview")
    preview = response.json()
    
    print(f"   Preview available: {preview['name']}")
    print(f"   Audio path: {preview['audio_path']}")
    
    # 6. Delete voice (optional - uncomment to test)
    # print("\n6️⃣ Delete Voice...")
    # response = requests.delete(f"{BASE_URL}/api/v1/voices/{voice_id}")
    # if response.status_code == 200:
    #     print(f"   ✓ Voice deleted")
    # else:
    #     print(f"   ✗ Delete failed")
    
    print("\n" + "="*60)
    print("✅ All Voice API tests passed!")


if __name__ == "__main__":
    try:
        test_voice_api()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
