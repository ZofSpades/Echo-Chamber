"""
Download all required ML models for Echo Chamber
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

import whisper
from TTS.api import TTS
from transformers import pipeline
import torch


def check_gpu():
    """Check GPU availability"""
    if torch.cuda.is_available():
        print(f"✓ GPU detected: {torch.cuda.get_device_name(0)}")
        print(f"  VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        return True
    else:
        print("⚠️  No GPU detected - will use CPU (slower)")
        return False


def download_whisper(model_size="medium"):
    """Download Whisper model"""
    print(f"\n{'='*60}")
    print(f"📥 Downloading Whisper ({model_size})...")
    print(f"{'='*60}")
    
    try:
        model = whisper.load_model(model_size)
        print(f"✓ Whisper {model_size} downloaded successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to download Whisper: {e}")
        return False


def download_tts(model_name="tts_models/multilingual/multi-dataset/xtts_v2"):
    """Download TTS model"""
    print(f"\n{'='*60}")
    print(f"📥 Downloading Coqui TTS (XTTS-v2)...")
    print(f"This is a large model (~2GB), please be patient...")
    print(f"{'='*60}")
    
    try:
        tts = TTS(model_name=model_name)
        print(f"✓ TTS model downloaded successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to download TTS: {e}")
        print("\n⚠️  Trying fallback TTS model...")
        try:
            tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
            print(f"✓ Fallback TTS model downloaded")
            return True
        except Exception as e2:
            print(f"❌ Fallback also failed: {e2}")
            return False


def download_emotion_model(model_name="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"):
    """Download emotion recognition model"""
    print(f"\n{'='*60}")
    print(f"📥 Downloading Emotion Recognition model...")
    print(f"{'='*60}")
    
    try:
        emotion_classifier = pipeline(
            "audio-classification",
            model=model_name
        )
        print(f"✓ Emotion model downloaded successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to download Emotion model: {e}")
        print("⚠️  Emotion detection will be unavailable")
        return False


def main():
    """Download all models"""
    print("="*60)
    print("🚀 ECHO CHAMBER - Model Downloader")
    print("="*60)
    
    # Check GPU
    has_gpu = check_gpu()
    
    print("\nThis script will download the following:")
    print("  1. Whisper ASR (medium) - ~1.5 GB")
    print("  2. Coqui TTS XTTS-v2 - ~2 GB")
    print("  3. Emotion Recognition - ~1 GB")
    print("\nTotal download size: ~4-5 GB")
    print("This may take 10-30 minutes depending on your connection.")
    
    response = input("\nProceed with download? (y/n): ").strip().lower()
    
    if response != 'y':
        print("❌ Download cancelled")
        return
    
    results = []
    
    # Download Whisper
    results.append(("Whisper", download_whisper("medium")))
    
    # Download TTS
    results.append(("TTS", download_tts()))
    
    # Download Emotion model
    results.append(("Emotion", download_emotion_model()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Download Summary")
    print("="*60)
    
    for name, success in results:
        status = "✓ Success" if success else "❌ Failed"
        print(f"{name:20} {status}")
    
    all_success = all(success for _, success in results)
    
    if all_success:
        print("\n🎉 All models downloaded successfully!")
        print("\nYou can now run the demo:")
        print("  python scripts/cli_demo.py")
    else:
        print("\n⚠️  Some models failed to download")
        print("The system may still work with reduced functionality")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Download interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
