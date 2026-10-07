#!/bin/bash
# Minimal installation for quick testing
# This skips heavy ML libraries and uses mocks instead

set -e

echo "============================================================"
echo "🚀 Echo Chamber - Minimal Installation (for testing)"
echo "============================================================"

# Activate venv if not already activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Activating virtual environment..."
    source ../backend/venv/bin/activate
fi

echo ""
echo "📦 Installing core web framework..."
pip install fastapi uvicorn[standard] pydantic pydantic-settings python-dotenv python-multipart websockets

echo ""
echo "📦 Installing basic audio processing..."
pip install numpy scipy soundfile

echo ""
echo "✅ Minimal installation complete!"
echo ""
echo "⚠️  Note: ML models (Whisper, TTS) are NOT installed."
echo "   The API will run but transcription/synthesis won't work."
echo ""
echo "To install full version:"
echo "  bash scripts/install_deps.sh"
echo ""
