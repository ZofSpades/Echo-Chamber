# Echo Chamber 🎙️🔮

**Voice Personality Swap System** - Have conversations with AI in any voice you can imagine.

---

## 🎯 What is Echo Chamber?

Echo Chamber is an advanced voice interaction system that lets you:
- 🗣️ Have conversations with AI that speaks in any cloned voice
- 🎭 Create AI personalities with unique traits and speaking styles
- 🤼 Watch AI personalities debate topics in real-time
- 🎨 Transform your voice to sound like anyone else
- 🧠 Detect and manipulate emotions in conversations
- ⏰ Talk to "past" or "future" versions of yourself

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- NVIDIA GPU (12GB+ VRAM recommended)
- WSL2 (for Windows users)
- 50GB free disk space

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/echo-chamber.git
cd echo-chamber

# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # Windows WSL: source venv/bin/activate
pip install -r requirements.txt

# Download models (takes ~10 minutes)
python ../scripts/download_models.py

# Setup environment
cp .env.example .env
# Edit .env with your settings

# Run the app
python -m uvicorn app.main:app --reload
```

---

## 📚 Documentation

- [Project Master Plan](PROJECT_MASTER_PLAN.md) - Complete technical documentation
- [Progress Tracker](PROGRESS_TRACKER.md) - Development progress
- [Changelog](CHANGELOG.md) - Version history

---

## 🎮 Features

### Current Features (Phase 1)
- ✅ Basic speech-to-text (Whisper)
- ✅ Text-to-speech synthesis (Coqui TTS)
- ✅ Simple conversation loop
- ✅ CLI interface

### Coming Soon (Phase 2-3)
- 🔄 Voice cloning
- 🔄 Emotion detection
- 🔄 Multi-personality debates
- 🔄 Real-time voice conversion
- 🔄 Web interface

---

## 🏗️ Tech Stack

- **Backend**: FastAPI, Python 3.10+
- **ML Models**: Whisper, Coqui TTS, Wav2Vec2
- **Database**: PostgreSQL, Redis
- **Frontend**: React, TypeScript, Tailwind CSS
- **Deployment**: Docker, AWS

---

## 📁 Project Structure

```
echo-chamber/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── models/            # ML models storage
├── data/              # Audio and personality data
├── scripts/           # Utility scripts
└── docs/              # Documentation
```

---

## 🤝 Contributing

Contributions are welcome! Please check out our [Contributing Guide](CONTRIBUTING.md).

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- OpenAI Whisper
- Coqui AI TTS
- Hugging Face Transformers
- RVC Project

---

**Built with 🔥 by [Your Name]**
