"""
Test conversation with emotion detection
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.llm import LLMEngine, PersonalityManager
from app.core.emotion import EmotionDetector, EmotionModifier
import time


def test_emotion_conversation():
    """Test conversation with emotion awareness"""
    print("=" * 60)
    print("😊 Testing Emotion-Aware Conversation")
    print("=" * 60)
    
    # Initialize all components
    print("\n📦 Initializing...")
    tts = TTSEngine()
    asr = ASREngine(model_size="base")
    llm = LLMEngine(provider="mock")
    pm = PersonalityManager()
    emotion_detector = EmotionDetector()
    emotion_modifier = EmotionModifier()
    
    # Test conversation
    personality = pm.get_personality("philosopher")
    
    test_messages = [
        "Hello! How are you today?",
        "I'm feeling a bit worried about the future.",
        "Thank you, that helps!"
    ]
    
    print(f"\n🎭 Using personality: {personality['name']}")
    print("=" * 60)
    
    for user_msg in test_messages:
        print(f"\n💬 User: {user_msg}")
        
        # Generate AI response
        ai_response = llm.generate_response(user_msg, personality)
        print(f"🤖 {personality['name']}: {ai_response}")
        
        # Synthesize to audio
        audio_file = f"../data/audio/generated/emotion_test_{int(time.time())}.mp3"
        tts.synthesize(ai_response, audio_file)
        
        # Detect emotion from AI response
        print("\n🎭 Analyzing AI emotion...")
        emotion, confidence = emotion_detector.detect_emotion(audio_file)
        emoji = emotion_detector.get_emotion_color(emotion)
        
        print(f"   Emotion: {emotion} {emoji}")
        print(f"   Confidence: {confidence:.2%}")
        
        # Suggest tone
        tone = emotion_modifier.suggest_response_tone(emotion)
        print(f"   Suggested tone for next: {tone}")
        
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print("✅ Emotion-aware conversation test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_emotion_conversation()
