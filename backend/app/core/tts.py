"""
Text-to-Speech using Coqui TTS
"""
from TTS.api import TTS
import torch
from typing import Optional
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class TTSEngine:
    """Coqui TTS for text-to-speech synthesis"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize TTS Engine
        
        Args:
            model_name: TTS model name (uses XTTS-v2 by default)
        """
        self.model_name = model_name or settings.TTS_MODEL
        self.device = "cuda" if settings.USE_GPU and torch.cuda.is_available() else "cpu"
        self.voice_library = {}
        
        print(f"🔊 Loading TTS model '{self.model_name}' on {self.device}...")
        
        try:
            self.model = TTS(model_name=self.model_name).to(self.device)
            print(f"✓ TTS model loaded successfully")
        except Exception as e:
            print(f"❌ Error loading TTS model: {e}")
            print("Falling back to default model...")
            self.model = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC").to(self.device)
    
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
            voice_name: Name of voice from library (None for default)
            language: Language code
            speed: Speech speed (1.0 = normal)
            
        Returns:
            True if successful
        """
        try:
            # Create output directory if needed
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Check if model supports voice cloning
            if voice_name and voice_name in self.voice_library:
                # Voice cloning with XTTS
                speaker_wav = self.voice_library[voice_name]
                
                self.model.tts_to_file(
                    text=text,
                    speaker_wav=speaker_wav,
                    language=language,
                    file_path=output_path,
                    speed=speed
                )
            else:
                # Standard TTS (no cloning)
                self.model.tts_to_file(
                    text=text,
                    file_path=output_path
                )
            
            print(f"✓ Audio synthesized: {output_path}")
            return True
            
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
