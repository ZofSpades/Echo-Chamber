"""
Text-to-Speech using gTTS (Google Text-to-Speech) and pyttsx3
Fallback for when Coqui TTS is not available
"""
from gtts import gTTS
import pyttsx3
from typing import Optional
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class TTSEngine:
    """TTS Engine using gTTS and pyttsx3"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize TTS Engine
        
        Args:
            model_name: TTS model name (not used with gTTS, kept for compatibility)
        """
        self.model_name = model_name or "gTTS"
        self.voice_library = {}
        self.use_online = True  # Try gTTS first, fallback to pyttsx3
        
        print(f"🔊 Initializing TTS engine '{self.model_name}'...")
        
        # Try to initialize pyttsx3 as fallback
        try:
            self.offline_engine = pyttsx3.init()
            print(f"✓ Offline TTS (pyttsx3) initialized")
        except Exception as e:
            print(f"⚠️  Offline TTS not available: {e}")
            self.offline_engine = None
        
        print(f"✓ TTS engine ready (gTTS + pyttsx3 fallback)")
    
    def add_voice(self, name: str, reference_audio_path: str) -> bool:
        """
        Add a voice to the library
        
        Args:
            name: Voice name/identifier
            reference_audio_path: Path to reference audio for voice cloning
            
        Returns:
            True if successful
        """
        if not os.path.exists(reference_audio_path):
            print(f"❌ Reference audio not found: {reference_audio_path}")
            return False
        
        self.voice_library[name] = reference_audio_path
        print(f"✓ Voice '{name}' added to library")
        return True
    
    def list_voices(self):
        """List all available voices"""
        return list(self.voice_library.keys())
    
    def synthesize(
        self,
        text: str,
        output_path: str,
        voice_name: Optional[str] = None,
        language: str = "en",
        speed: float = 1.0
    ) -> bool:
        """
        Synthesize speech from text
        
        Args:
            text: Text to synthesize
            output_path: Output audio file path
            voice_name: Name of voice from library (ignored for now)
            language: Language code
            speed: Speech speed (1.0 = normal)
            
        Returns:
            True if successful
        """
        try:
            # Create output directory if needed
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Try online TTS first (gTTS)
            if self.use_online:
                try:
                    tts = gTTS(text=text, lang=language, slow=(speed < 0.8))
                    tts.save(output_path)
                    print(f"✓ Audio synthesized with gTTS: {output_path}")
                    return True
                except Exception as e:
                    print(f"⚠️  gTTS failed: {e}, trying offline...")
                    self.use_online = False
            
            # Fallback to offline TTS (pyttsx3)
            if self.offline_engine:
                # Adjust voice speed
                self.offline_engine.setProperty('rate', int(150 * speed))
                
                # Save to file
                self.offline_engine.save_to_file(text, output_path)
                self.offline_engine.runAndWait()
                
                print(f"✓ Audio synthesized with pyttsx3: {output_path}")
                return True
            
            print(f"❌ No TTS engine available")
            return False
            
        except Exception as e:
            print(f"❌ TTS Error: {str(e)}")
            return False
    
    def synthesize_with_emotion(
        self,
        text: str,
        output_path: str,
        emotion: str = "neutral",
        voice_name: Optional[str] = None
    ) -> bool:
        """
        Synthesize speech with emotion
        
        Args:
            text: Text to synthesize
            output_path: Output audio file path
            emotion: Emotion (happy, sad, angry, neutral)
            voice_name: Voice name
            
        Returns:
            True if successful
        """
        # Modify text with emotion markers (simplified approach)
        emotion_modifiers = {
            'happy': {'speed': 1.1, 'prefix': ''},
            'sad': {'speed': 0.9, 'prefix': ''},
            'angry': {'speed': 1.2, 'prefix': ''},
            'neutral': {'speed': 1.0, 'prefix': ''}
        }
        
        modifier = emotion_modifiers.get(emotion, emotion_modifiers['neutral'])
        modified_text = modifier['prefix'] + text
        
        return self.synthesize(
            text=modified_text,
            output_path=output_path,
            voice_name=voice_name,
            speed=modifier['speed']
        )


if __name__ == "__main__":
    # Test TTS
    print("Testing Coqui TTS...")
    
    # Note: This will download the model if not already cached
    tts = TTSEngine()
    print(f"✓ TTS Engine ready on {tts.device}")
    print(f"  Model: {tts.model_name}")
