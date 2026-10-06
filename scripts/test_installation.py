"""
Test Echo Chamber installation
Verify all components are working
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))


def test_imports():
    """Test if all required packages can be imported"""
    print("Testing imports...")
    
    tests = [
        ("FastAPI", "fastapi"),
        ("Pydantic", "pydantic"),
        ("Whisper", "whisper"),
        ("TTS", "TTS"),
        ("Transformers", "transformers"),
        ("Torch", "torch"),
        ("Librosa", "librosa"),
        ("Soundfile", "soundfile"),
        ("NumPy", "numpy"),
        ("Redis", "redis"),
    ]
    
    results = []
    
    for name, package in tests:
        try:
            __import__(package)
            print(f"  ✓ {name}")
            results.append((name, True))
        except ImportError as e:
            print(f"  ❌ {name} - {e}")
            results.append((name, False))
    
    return results


def test_torch_gpu():
    """Test PyTorch GPU availability"""
    print("\nTesting GPU...")
    
    try:
        import torch
        
        if torch.cuda.is_available():
            print(f"  ✓ GPU available: {torch.cuda.get_device_name(0)}")
            print(f"    VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            print(f"    CUDA version: {torch.version.cuda}")
            return True
        else:
            print(f"  ⚠️  No GPU detected - will use CPU")
            return False
    except Exception as e:
        print(f"  ❌ Error checking GPU: {e}")
        return False


def test_config():
    """Test configuration"""
    print("\nTesting configuration...")
    
    try:
        from config import settings, setup_directories
        
        print(f"  ✓ Config loaded")
        print(f"    App: {settings.APP_NAME} v{settings.APP_VERSION}")
        print(f"    Whisper model: {settings.WHISPER_MODEL_SIZE}")
        print(f"    Sample rate: {settings.SAMPLE_RATE} Hz")
        
        setup_directories()
        print(f"  ✓ Directories created")
        
        return True
    except Exception as e:
        print(f"  ❌ Config error: {e}")
        return False


def test_core_modules():
    """Test core modules"""
    print("\nTesting core modules...")
    
    results = []
    
    # Test Audio Processor
    try:
        from app.core.audio_processor import AudioProcessor
        processor = AudioProcessor()
        print(f"  ✓ Audio Processor")
        results.append(("Audio Processor", True))
    except Exception as e:
        print(f"  ❌ Audio Processor: {e}")
        results.append(("Audio Processor", False))
    
    # Test ASR (don't load model yet)
    try:
        from app.core import asr
        print(f"  ✓ ASR module")
        results.append(("ASR module", True))
    except Exception as e:
        print(f"  ❌ ASR module: {e}")
        results.append(("ASR module", False))
    
    # Test TTS (don't load model yet)
    try:
        from app.core import tts
        print(f"  ✓ TTS module")
        results.append(("TTS module", True))
    except Exception as e:
        print(f"  ❌ TTS module: {e}")
        results.append(("TTS module", False))
    
    return results


def test_fastapi():
    """Test FastAPI app"""
    print("\nTesting FastAPI app...")
    
    try:
        from app.main import app
        print(f"  ✓ FastAPI app created")
        print(f"    Title: {app.title}")
        print(f"    Version: {app.version}")
        return True
    except Exception as e:
        print(f"  ❌ FastAPI error: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("🧪 ECHO CHAMBER - Installation Test")
    print("="*60)
    
    all_results = []
    
    # Test imports
    import_results = test_imports()
    all_results.extend(import_results)
    
    # Test GPU
    gpu_available = test_torch_gpu()
    all_results.append(("GPU", gpu_available))
    
    # Test config
    config_ok = test_config()
    all_results.append(("Config", config_ok))
    
    # Test core modules
    module_results = test_core_modules()
    all_results.extend(module_results)
    
    # Test FastAPI
    fastapi_ok = test_fastapi()
    all_results.append(("FastAPI", fastapi_ok))
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in all_results if result)
    total = len(all_results)
    
    for name, result in all_results:
        status = "✓" if result else "❌"
        print(f"{status} {name}")
    
    print(f"\n{passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! Installation looks good.")
        print("\nNext steps:")
        print("  1. Download models: python scripts/download_models.py")
        print("  2. Run demo: python scripts/cli_demo.py")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        print("\nMake sure you have installed all dependencies:")
        print("  pip install -r backend/requirements.txt")
    
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()
