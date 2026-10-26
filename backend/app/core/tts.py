"""
Text-to-Speech with Voice Cloning Support
Supports gTTS (fallback), pyttsx3 (offline), and Coqui TTS (voice cloning)
"""
from gtts import gTTS
import pyttsx3
from typing import Optional
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class TTSEngine:
    """TTS Engine with Voice Cloning Support"""
    
    def __init__(self, model_name: str = None, enable_cloning: bool = True):
        """
        Initialize TTS Engine
        
        Args:
            model_name: TTS model name
            enable_cloning: Try to enable voice cloning (Coqui TTS)
        """
        self.model_name = model_name or "gTTS"
        self.voice_library = {}
        self.use_online = True  # Try gTTS first
        self.cloning_enabled = False
        self.coqui_tts = None
        
        print(f"🔊 Initializing TTS engine '{self.model_name}'...")
        
        # Try to initialize Coqui TTS for voice cloning
        if enable_cloning:
            try:
                from TTS.api import TTS as CoquiTTS
                self.coqui_tts = CoquiTTS("tts_models/multilingual/multi-dataset/xtts_v2")
                self.cloning_enabled = True
                print(f"✓ Coqui TTS initialized - Voice cloning ENABLED! 🎙️")
            except ImportError:
                print(f"ℹ️  Coqui TTS not installed - voice cloning disabled")
                print(f"   Install with: pip install TTS")
            except Exception as e:
                print(f"ℹ️  Coqui TTS initialization failed: {e}")
                print(f"   Falling back to gTTS (no voice cloning)")
        
        # Try to initialize pyttsx3 as fallback
        try:
            self.offline_engine = pyttsx3.init()
            print(f"✓ Offline TTS (pyttsx3) initialized")
        except Exception as e:
            print(f"⚠️  Offline TTS not available: {e}")
            self.offline_engine = None
        
        engine_type = "Coqui TTS (voice cloning)" if self.cloning_enabled else "gTTS + pyttsx3 (generic)"
        print(f"✓ TTS engine ready ({engine_type})")
    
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
        Synthesize speech from text with optional voice cloning
        
        Args:
            text: Text to synthesize
            output_path: Output audio file path
            voice_name: Name of voice from library (for cloning)
            language: Language code
            speed: Speech speed (1.0 = normal)
            
        Returns:
            True if successful
        """
        try:
            # Create output directory if needed
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Try voice cloning if enabled and voice provided
            if self.cloning_enabled and voice_name and voice_name in self.voice_library:
                try:
                    reference_audio = self.voice_library[voice_name]
                    print(f"🎙️ Cloning voice '{voice_name}' from: {reference_audio}")
                    
                    self.coqui_tts.tts_to_file(
                        text=text,
                        file_path=output_path,
                        speaker_wav=reference_audio,
                        language=language,
                        speed=speed
                    )
                    
                    print(f"✓ Voice cloned speech synthesized: {output_path}")
                    return True
                except Exception as e:
                    print(f"⚠️  Voice cloning failed: {e}, falling back to gTTS")
            
            # Fallback to online TTS (gTTS)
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
