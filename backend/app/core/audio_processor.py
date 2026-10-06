"""
Audio processing utilities
Handles: noise reduction, normalization, VAD, resampling
"""
import numpy as np
import librosa
import soundfile as sf
import noisereduce as nr
from typing import Tuple, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class AudioProcessor:
    """Process audio for ASR and TTS"""
    
    def __init__(self, sample_rate: int = None):
        self.sample_rate = sample_rate or settings.SAMPLE_RATE
        
    def load_audio(self, file_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Tuple of (audio_data, sample_rate)
        """
        audio, sr = librosa.load(file_path, sr=None, mono=True)
        return audio, sr
    
    def save_audio(self, audio: np.ndarray, file_path: str, sample_rate: int = None):
        """
        Save audio to file
        
        Args:
            audio: Audio data
            file_path: Output path
            sample_rate: Sample rate (uses default if None)
        """
        sr = sample_rate or self.sample_rate
        sf.write(file_path, audio, sr)
        
    def reduce_noise(self, audio: np.ndarray, sr: int = None) -> np.ndarray:
        """
        Reduce noise in audio using spectral gating
        
        Args:
            audio: Audio data
            sr: Sample rate
            
        Returns:
            Denoised audio
        """
        sr = sr or self.sample_rate
        
        # Apply noise reduction
        reduced_noise = nr.reduce_noise(
            y=audio,
            sr=sr,
            stationary=True,
            prop_decrease=0.8
        )
        
        return reduced_noise
    
    def normalize_audio(self, audio: np.ndarray, target_db: float = -3.0) -> np.ndarray:
        """
        Normalize audio to target dB level
        
        Args:
            audio: Audio data
            target_db: Target peak level in dB
            
        Returns:
            Normalized audio
        """
        # Calculate current peak
        current_peak = np.abs(audio).max()
        
        if current_peak == 0:
            return audio
        
        # Calculate target peak from dB
        target_peak = 10 ** (target_db / 20)
        
        # Normalize
        normalized = audio * (target_peak / current_peak)
        
        return normalized
    
    def resample(self, audio: np.ndarray, orig_sr: int, target_sr: int = None) -> np.ndarray:
        """
        Resample audio to target sample rate
        
        Args:
            audio: Audio data
            orig_sr: Original sample rate
            target_sr: Target sample rate
            
        Returns:
            Resampled audio
        """
        target_sr = target_sr or self.sample_rate
        
        if orig_sr == target_sr:
            return audio
        
        resampled = librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)
        return resampled
    
    def detect_speech(self, audio: np.ndarray, sr: int = None) -> bool:
        """
        Detect if audio contains speech using energy threshold
        
        Args:
            audio: Audio data
            sr: Sample rate
            
        Returns:
            True if speech detected, False otherwise
        """
        sr = sr or self.sample_rate
        
        # Calculate RMS energy
        rms = librosa.feature.rms(y=audio)[0]
        
        # Simple threshold-based detection
        energy_threshold = 0.01
        speech_ratio = np.sum(rms > energy_threshold) / len(rms)
        
        return speech_ratio > 0.1  # At least 10% of frames have speech
    
    def process(
        self,
        audio_path: str,
        reduce_noise: bool = True,
        normalize: bool = True,
        target_sr: int = None
    ) -> Tuple[np.ndarray, int]:
        """
        Complete audio processing pipeline
        
        Args:
            audio_path: Input audio file path
            reduce_noise: Whether to apply noise reduction
            normalize: Whether to normalize audio
            target_sr: Target sample rate
            
        Returns:
            Tuple of (processed_audio, sample_rate)
        """
        # Load audio
        audio, sr = self.load_audio(audio_path)
        
        # Noise reduction
        if reduce_noise:
            audio = self.reduce_noise(audio, sr)
        
        # Normalize
        if normalize:
            audio = self.normalize_audio(audio)
        
        # Resample if needed
        target_sr = target_sr or self.sample_rate
        if sr != target_sr:
            audio = self.resample(audio, sr, target_sr)
            sr = target_sr
        
        # Check if speech exists
        if not self.detect_speech(audio, sr):
            print("⚠️ Warning: No speech detected in audio")
        
        return audio, sr


if __name__ == "__main__":
    # Test audio processor
    processor = AudioProcessor()
    print("✓ Audio Processor initialized")
    print(f"  Sample rate: {processor.sample_rate} Hz")
