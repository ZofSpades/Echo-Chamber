"""
Test ASR (Whisper) functionality
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.asr import ASREngine

def main():
    print("🎤 Testing ASR Engine (Whisper)...")
    print("⏳ Loading Whisper model (this may take a minute)...\n")
    
    # Initialize ASR with smaller model for testing
    asr = ASREngine(model_size="base")  # Use 'base' for speed
    
    # Test with the generated TTS audio
    test_audio = "../data/audio/generated/test_tts.mp3"
    
    if not os.path.exists(test_audio):
        print(f"❌ Test audio not found: {test_audio}")
        print("   Run 'python scripts/test_tts.py' first to generate test audio")
        return
    
    print(f"📂 Testing with: {test_audio}")
    print("🔄 Transcribing...")
    
    result = asr.transcribe(test_audio)
    
    if result['success']:
        print(f"\n✅ ASR Test PASSED!")
        print(f"   Transcription: '{result['text']}'")
        print(f"   Language: {result['language']}")
        print(f"   Segments: {len(result['segments'])}")
    else:
        print(f"\n❌ ASR Test FAILED")
        print(f"   Error: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main()
