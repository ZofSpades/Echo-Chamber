"""
Test TTS functionality
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.tts import TTSEngine

def main():
    print("🔊 Testing TTS Engine...")
    
    # Initialize TTS
    tts = TTSEngine()
    
    # Test synthesis
    text = "Hello! This is Echo Chamber text to speech. The system is working!"
    output_path = "../data/audio/generated/test_tts.mp3"
    
    print(f"\n📝 Text: '{text}'")
    print(f"📂 Output: {output_path}")
    
    success = tts.synthesize(text, output_path)
    
    if success:
        print(f"\n✅ TTS Test PASSED!")
        print(f"   Audio saved to: {output_path}")
        print(f"   You can play it to hear the result!")
    else:
        print(f"\n❌ TTS Test FAILED")

if __name__ == "__main__":
    main()
