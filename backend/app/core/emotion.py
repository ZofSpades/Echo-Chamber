"""
Emotion Detection from audio using Wav2Vec2
"""
import os
import sys
import torch
from typing import Dict, Tuple

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class EmotionDetector:
    """Detect emotions from audio using pre-trained model"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize Emotion Detector
        
        Args:
            model_name: HuggingFace model name for emotion detection
        """
        self.model_name = model_name or settings.EMOTION_MODEL
        self.device = "cuda" if settings.USE_GPU and torch.cuda.is_available() else "cpu"
        
        print(f"😊 Loading Emotion Detection model...")
        print(f"   Model: {self.model_name}")
        print(f"   Device: {self.device}")
        
        try:
            from transformers import pipeline
            
            self.classifier = pipeline(
                "audio-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1
            )
            
            print(f"✓ Emotion Detection ready!")
            self.available = True
            
        except Exception as e:
            print(f"⚠️  Emotion model not available: {e}")
            print(f"   Using mock emotion detection")
            self.classifier = None
            self.available = False
    
    def detect_emotion(self, audio_path: str, top_k: int = 1) -> Tuple[str, float]:
        """
        Detect emotion from audio file
        
        Args:
            audio_path: Path to audio file
            top_k: Number of top predictions to return
            
        Returns:
            Tuple of (emotion_label, confidence_score)
        """
        if not self.available:
            return self._detect_mock(audio_path)
        
        try:
            results = self.classifier(audio_path, top_k=top_k)
            
            if isinstance(results, list) and len(results) > 0:
                top_result = results[0]
                emotion = top_result['label']
                confidence = top_result['score']
                
                return emotion, confidence
            
            return "neutral", 0.5
            
        except Exception as e:
            print(f"⚠️  Emotion detection error: {e}")
            return self._detect_mock(audio_path)
    
    def _detect_mock(self, audio_path: str) -> Tuple[str, float]:
        """Mock emotion detection based on audio length"""
        try:
            import soundfile as sf
            audio, sr = sf.read(audio_path)
            duration = len(audio) / sr
            
            # Simple heuristic: longer audio = more emotional
            if duration < 2:
                return "neutral", 0.7
            elif duration < 4:
                return "happy", 0.6
            else:
                return "calm", 0.6
        except:
            return "neutral", 0.5
    
    def get_emotion_color(self, emotion: str) -> str:
        """Get color emoji for emotion"""
        emotion_colors = {
            'happy': '😊',
            'sad': '😢',
            'angry': '😠',
            'fear': '😨',
            'disgust': '🤢',
            'surprise': '😮',
            'neutral': '😐',
            'calm': '😌'
        }
        return emotion_colors.get(emotion.lower(), '😐')


class EmotionModifier:
    """Modify AI responses based on detected emotions"""
    
    def __init__(self):
        """Initialize emotion modifier"""
        self.emotion_responses = {
            'happy': {
                'prefix': '',
                'style': 'enthusiastic and positive',
                'modifier': 'The user seems happy! Match their energy.'
            },
            'sad': {
                'prefix': '',
                'style': 'gentle and supportive',
                'modifier': 'The user seems sad. Be compassionate and supportive.'
            },
            'angry': {
                'prefix': '',
                'style': 'calm and understanding',
                'modifier': 'The user seems upset. Be calm and de-escalate.'
            },
            'neutral': {
                'prefix': '',
                'style': 'conversational',
                'modifier': ''
            },
            'fear': {
                'prefix': '',
                'style': 'reassuring and calm',
                'modifier': 'The user seems anxious. Be reassuring.'
            }
        }
    
    def modify_prompt(self, base_prompt: str, emotion: str, confidence: float) -> str:
        """
        Modify system prompt based on detected emotion
        
        Args:
            base_prompt: Original system prompt
            emotion: Detected emotion
            confidence: Detection confidence
            
        Returns:
            Modified prompt
        """
        if confidence < 0.5:
            return base_prompt
        
        emotion_config = self.emotion_responses.get(emotion, self.emotion_responses['neutral'])
        
        if emotion_config['modifier']:
            return f"{base_prompt}\n\n{emotion_config['modifier']}"
        
        return base_prompt
    
    def suggest_response_tone(self, emotion: str) -> str:
        """Suggest appropriate response tone for emotion"""
        emotion_config = self.emotion_responses.get(emotion, self.emotion_responses['neutral'])
        return emotion_config['style']


if __name__ == "__main__":
    # Test emotion detection
    print("Testing Emotion Detection...")
    
    detector = EmotionDetector()
    
    # Test with generated audio
    test_file = "../data/audio/generated/test_tts.mp3"
    
    if os.path.exists(test_file):
        print(f"\n📂 Testing with: {test_file}")
        emotion, confidence = detector.detect_emotion(test_file)
        emoji = detector.get_emotion_color(emotion)
        
        print(f"🎭 Detected emotion: {emotion} {emoji}")
        print(f"📊 Confidence: {confidence:.2f}")
        
        # Test modifier
        modifier = EmotionModifier()
        tone = modifier.suggest_response_tone(emotion)
        print(f"💡 Suggested tone: {tone}")
    else:
        print(f"⚠️  Test file not found: {test_file}")
        print(f"   Run 'python scripts/test_tts.py' first")
