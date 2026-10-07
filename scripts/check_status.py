"""
Check current installation status of Echo Chamber
"""
import sys
import subprocess

def check_package(package_name):
    """Check if a package is installed"""
    try:
        __import__(package_name)
        return True
    except (ImportError, OSError, Exception) as e:
        # Handle various import errors (missing deps, broken installs, etc.)
        return False

def get_package_version(package_name):
    """Get installed package version"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", package_name],
            capture_output=True,
            text=True
        )
        for line in result.stdout.split('\n'):
            if line.startswith('Version:'):
                return line.split(':')[1].strip()
        return "unknown"
    except:
        return "not installed"

def main():
    print("=" * 60)
    print("📊 Echo Chamber - Installation Status")
    print("=" * 60)
    
    packages = {
        "Core Framework": [
            ("fastapi", "FastAPI"),
            ("uvicorn", "Uvicorn"),
            ("pydantic", "Pydantic"),
        ],
        "Audio Processing": [
            ("numpy", "NumPy"),
            ("scipy", "SciPy"),
            ("soundfile", "SoundFile"),
            ("librosa", "Librosa"),
            ("pydub", "Pydub"),
        ],
        "ML Framework": [
            ("torch", "PyTorch"),
            ("torchaudio", "TorchAudio"),
            ("transformers", "Transformers"),
        ],
        "ML Models": [
            ("whisper", "Whisper"),
            ("TTS", "Coqui TTS"),
        ],
        "Other": [
            ("redis", "Redis"),
            ("websockets", "WebSockets"),
        ]
    }
    
    total = 0
    installed = 0
    
    for category, pkg_list in packages.items():
        print(f"\n{category}:")
        for module_name, display_name in pkg_list:
            total += 1
            if check_package(module_name):
                version = get_package_version(module_name)
                print(f"  ✅ {display_name:20} v{version}")
                installed += 1
            else:
                print(f"  ❌ {display_name:20} not installed")
    
    # Check GPU
    print(f"\nGPU Support:")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✅ CUDA available: {torch.cuda.get_device_name(0)}")
        else:
            print(f"  ⚠️  No GPU detected (CPU mode)")
    except:
        print(f"  ❌ PyTorch not installed (can't check GPU)")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Summary: {installed}/{total} packages installed ({installed/total*100:.0f}%)")
    print("=" * 60)
    
    if installed == total:
        print("\n🎉 All dependencies installed! Ready to roll.")
        print("\nNext steps:")
        print("  1. Download models: python scripts/download_models.py")
        print("  2. Run demo: python scripts/cli_demo.py")
    elif installed >= total * 0.5:
        print("\n⚠️  Partial installation. Some features may not work.")
        print("\nTo complete installation:")
        print("  bash scripts/install_deps.sh")
    else:
        print("\n❌ Most dependencies missing.")
        print("\nTo install:")
        print("  bash scripts/install_deps.sh")
    
    print("")

if __name__ == "__main__":
    main()
