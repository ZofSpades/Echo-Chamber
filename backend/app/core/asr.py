"""
Automatic Speech Recognition using OpenAI Whisper
"""
import whisper
import torch
from typing import Dict, List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class ASREngine:
    """Whisper ASR for speech-to-text"""
    
    def __init__(self, model_size: str = None):
        """
        Initialize Whisper ASR
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size or settings.WHISPER_MODEL_SIZE
        self.device = "cuda" if settings.USE_GPU and torch.cuda.is_available() else "cpu"
        
        print(f"🎤 Loading Whisper model '{self.model_size}' on {self.device}...")
        self.model = whisper.load_model(self.model_size, device=self.device)
        print(f"✓ Whisper model loaded successfully")
        
    def transcribe(
        self,
        audio_path: str,
        language: str = "en",
        task: str = "transcribe",
        temperature: float = 0.0,
        verbose: bool = False
    ) -> Dict:
        """
        Transcribe audio to text
        
        Args:
            audio_path: Path to audio file
            language: Language code (en, es, fr, etc.)
            task: 'transcribe' or 'translate'
            temperature: Sampling temperature (0 = deterministic)
            verbose: Print progress
            
        Returns:
            Dictionary with:
                - text: Full transcription
                - segments: List of segments with timestamps
                - language: Detected language
        """
        try:
            result = self.model.transcribe(
                audio_path,
                language=language,
                task=task,
                fp16=(self.device == "cuda"),
                temperature=temperature,
                verbose=verbose,
                beam_size=5,
                best_of=5
            )
            
            return {
                'text': result['text'].strip(),
                'segments': result.get('segments', []),
                'language': result.get('language', language),
                'success': True
            }
            
        except Exception as e:
            print(f"❌ ASR Error: {str(e)}")
            return {
                'text': '',
                'segments': [],
                'language': language,
                'success': False,
                'error': str(e)
            }
    
    def transcribe_with_timestamps(self, audio_path: str, language: str = "en") -> List[Dict]:
        """
        Transcribe audio with word-level timestamps
        
        Args:
            audio_path: Path to audio file
            language: Language code
            
        Returns:
            List of segments with start/end times and text
        """
        result = self.transcribe(audio_path, language=language)
        
        if not result['success']:
            return []
        
        segments = []
        for seg in result['segments']:
            segments.append({
                'start': seg['start'],
                'end': seg['end'],
                'text': seg['text'].strip()
            })
        
        return segments
    
    def detect_language(self, audio_path: str) -> str:
        """
        Detect language in audio
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Detected language code
        """
        # Load audio and pad/trim to 30 seconds
        audio = whisper.load_audio(audio_path)
        audio = whisper.pad_or_trim(audio)
        
        # Make log-Mel spectrogram
        mel = whisper.log_mel_spectrogram(audio).to(self.device)
        
        # Detect language
        _, probs = self.model.detect_language(mel)
        detected_lang = max(probs, key=probs.get)
        
        print(f"🌍 Detected language: {detected_lang} (confidence: {probs[detected_lang]:.2f})")
        
        return detected_lang


if __name__ == "__main__":
    # Test ASR
    print("Testing Whisper ASR...")
    
    asr = ASREngine(model_size="base")  # Use base for testing
    print(f"✓ ASR Engine ready on {asr.device}")
    print(f"  Model: {asr.model_size}")
