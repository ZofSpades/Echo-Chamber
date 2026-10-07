#!/bin/bash
# Install dependencies for Echo Chamber
# Run this in WSL with venv activated

set -e

echo "============================================================"
echo "🚀 Echo Chamber - Dependency Installation"
echo "============================================================"

# Activate venv if not already activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Activating virtual environment..."
    source ../backend/venv/bin/activate
fi

echo ""
echo "📦 Installing core dependencies (lightweight)..."
pip install --no-cache-dir fastapi uvicorn[standard] pydantic pydantic-settings python-dotenv

echo ""
echo "📦 Installing audio processing libraries..."
pip install --no-cache-dir numpy scipy soundfile pydub

echo ""
echo "📦 Installing PyTorch (CPU version - this will take a while)..."
pip install --no-cache-dir torch torchaudio --extra-index-url https://download.pytorch.org/whl/cpu

echo ""
echo "📦 Installing ML models (this will take several minutes)..."
pip install --no-cache-dir openai-whisper librosa transformers

echo ""
echo "📦 Installing TTS..."
pip install --no-cache-dir TTS

echo ""
echo "📦 Installing remaining dependencies..."
pip install --no-cache-dir python-multipart websockets redis aiofiles

echo ""
echo "============================================================"
echo "✅ Installation complete!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "  1. Test installation: python scripts/test_installation.py"
echo "  2. Download models: python scripts/download_models.py"
echo "  3. Run demo: python scripts/cli_demo.py"
echo ""
