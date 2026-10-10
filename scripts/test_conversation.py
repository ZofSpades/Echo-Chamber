"""
Test full conversation pipeline without microphone
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.llm import LLMEngine, PersonalityManager
import time


def test_conversation():
    """Test complete conversation flow"""
    print("=" * 60)
    print("🧪 Testing Complete Conversation Pipeline")
    print("=" * 60)
    
    # Initialize
    print("\n📦 Initializing components...")
    tts = TTSEngine()
    asr = ASREngine(model_size="base")
    llm = LLMEngine(provider="mock")
    pm = PersonalityManager()
    
    # Test with different personalities
    test_conversations = [
        {
            "personality": "future_you",
            "messages": [
                "Hello! How are you doing?",
                "What advice do you have for me?",
                "Thank you for the wisdom!"
            ]
        },
        {
            "personality": "motivational_coach",
            "messages": [
                "I'm feeling unmotivated today",
                "How do I stay focused?"
            ]
        }
    ]
    
    for conv in test_conversations:
        personality = pm.get_personality(conv["personality"])
        print("\n" + "=" * 60)
        print(f"🎭 Testing with: {personality['name']}")
        print("=" * 60)
        
        llm.clear_history()
        
        for user_msg in conv["messages"]:
            print(f"\n💬 User: {user_msg}")
            
            # LLM response
            ai_response = llm.generate_response(user_msg, personality)
            print(f"🤖 {personality['name']}: {ai_response}")
            
            # TTS
            audio_file = f"../data/audio/generated/test_{int(time.time())}.mp3"
            success = tts.synthesize(ai_response, audio_file)
            
            if success:
                print(f"✓ Audio generated: {audio_file}")
                
                # ASR (transcribe back)
                result = asr.transcribe(audio_file)
                if result['success']:
                    print(f"✓ ASR verified: '{result['text']}'")
                    
                    # Check if transcription matches (roughly)
                    original_words = set(ai_response.lower().split())
                    transcribed_words = set(result['text'].lower().split())
                    match_ratio = len(original_words & transcribed_words) / len(original_words)
                    
                    if match_ratio > 0.5:
                        print(f"✅ Pipeline working! ({match_ratio*100:.0f}% match)")
                    else:
                        print(f"⚠️  Transcription differs ({match_ratio*100:.0f}% match)")
            
            time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print("🎉 Conversation pipeline test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_conversation()
