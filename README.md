# 🎙️ Echo Chamber - Voice Personality Swap System

**Status**: Phase 2 Complete! Full backend with REST API + WebSocket ✅  
**Version**: 0.1.0  
**Last Updated**: December 12, 2026

> An ML-powered voice conversation system where AI personalities can debate, your voice can swap personalities, and emotions drive the conversation.

---

## 🚀 What is Echo Chamber?

Echo Chamber is a **crazy ML project** that combines:
- **Automatic Speech Recognition** (Whisper) - Turn speech into text
- **Text-to-Speech** (gTTS + pyttsx3) - Turn text into speech
- **Emotion Detection** (wav2vec2) - Detect emotions in voice
- **LLM Personalities** (5 unique AI personalities) - Different speaking styles
- **Multi-AI Debates** - Watch 3 AIs debate any topic
- **Real-time Streaming** - WebSocket support for live conversations

**Plus** (coming in Phase 3):
- **Voice Cloning** - Clone any voice with 10 seconds of audio
- **Voice Personality Swap** - Speak as Einstein, Obama, or your future self
- **Emotion Manipulation** - Amplify or dampen emotions in synthesized voice

---

## ⚡ Quick Start

### Prerequisites
- WSL Ubuntu (or Linux)
- Python 3.14+
- 2GB free disk space (for models)

### Installation
```bash
# Clone the repo
git clone <repo-url>
cd tts

# Create virtual environment
cd backend
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -m app.database

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Test It Out
```bash
# In another terminal
cd backend
source venv/bin/activate

# Test REST API
python test_api.py

# Test WebSocket
python test_websocket.py
```

---

## 🎯 Features

### ✅ Phase 1: Foundation (COMPLETE)
- [x] Whisper ASR (87% accuracy)
- [x] gTTS + pyttsx3 TTS
- [x] Audio processing pipeline
- [x] CLI interface
- [x] Full testing

### ✅ Phase 2: Core Features (COMPLETE)
- [x] Emotion detection (wav2vec2)
- [x] 5 AI personalities (Assistant, Future You, Coach, Philosopher, Comedian)
- [x] Multi-AI debates (3-way debates)
- [x] SQLite database (users, conversations, messages, voices)
- [x] REST API (8 endpoints)
- [x] WebSocket (real-time streaming)
- [x] Comprehensive tests

### ⏳ Phase 3: Advanced Features (NEXT)
- [ ] React web frontend
- [ ] Voice cloning (RVC)
- [ ] Voice library management UI
- [ ] Emotion manipulation
- [ ] Advanced personality customization

### ⏳ Phase 4-5: Polish & Deployment
- [ ] Performance optimization
- [ ] Docker containerization
- [ ] Cloud deployment
- [ ] CI/CD pipeline

---

## 📡 API Endpoints

### REST API
```
GET  /health                          - Health check
GET  /                                - API info
GET  /api/v1/personalities            - List all personalities
POST /api/v1/conversations/           - Create conversation
GET  /api/v1/conversations/           - List conversations
GET  /api/v1/conversations/{id}       - Get conversation details
POST /api/v1/conversations/{id}/respond          - Send text, get AI response
POST /api/v1/conversations/{id}/transcribe       - Upload audio → AI response
```

### WebSocket
```
ws://localhost:8000/ws/conversation/{id}

Message Types:
- text: Send text message
- audio: Send audio (base64)
- control: ping/pong, close

Response Types:
- status: Processing updates
- transcription: ASR result
- emotion: Emotion detection
- response: AI text response
- audio: AI audio response (base64)
```

---

## 🤖 AI Personalities

### 1. Assistant
- **Traits**: Helpful, friendly, concise
- **Style**: Clear and conversational
- **Use**: General questions, helpful advice

### 2. Future You (2034)
- **Traits**: Wise, reflective, slightly cynical, humorous
- **Style**: Uses metaphors, speaks with hindsight
- **Use**: Life advice from your future self

### 3. Coach
- **Traits**: Energetic, encouraging, direct, no-nonsense
- **Style**: Short punchy sentences, motivational
- **Use**: Motivation, fitness, goal-setting

### 4. The Philosopher
- **Traits**: Thoughtful, questioning, deep, calm
- **Style**: Answers questions with questions
- **Use**: Deep discussions, meaning of life

### 5. The Comedian
- **Traits**: Funny, sarcastic, witty, playful
- **Style**: Uses humor and jokes
- **Use**: Entertainment, light conversations

---

## 🧪 Examples

### Example 1: Text Conversation
```python
import requests

# Create conversation
response = requests.post("http://localhost:8000/api/v1/conversations/", json={
    "title": "Chat with Comedian",
    "personality_name": "comedian",
    "mode": "single"
})
conv_id = response.json()['id']

# Send message
response = requests.post(
    f"http://localhost:8000/api/v1/conversations/{conv_id}/respond",
    params={"user_message": "Tell me a joke about AI"}
)
print(response.json()['ai_response'])
# Output: "Why did the neural network go to therapy? It had too many layers of emotional baggage!"
```

### Example 2: Audio Transcription + Response
```python
# Upload audio file
with open("my_voice.wav", "rb") as f:
    files = {"audio_file": f}
    response = requests.post(
        f"http://localhost:8000/api/v1/conversations/{conv_id}/transcribe",
        files=files
    )

result = response.json()
print(f"You said: {result['transcription']}")
print(f"Emotion: {result['emotion']} ({result['confidence']:.2f})")
print(f"AI says: {result['ai_response']}")
print(f"Audio: {result['audio_path']}")
```

### Example 3: Multi-AI Debate
```python
from app.core.debate import AudioDebateManager

# Start 3-way debate
debater = AudioDebateManager(personalities=["philosopher", "comedian", "coach"])
audio_files = debater.start_debate(
    topic="Is AI going to replace humans?",
    num_turns=3
)

# Output: 9 audio files (3 turns × 3 speakers)
```

---

## 📊 Statistics

### Code
- **Files**: 50+
- **Lines of Code**: ~7,000+
- **Git Commits**: 17 (with good messages!)
- **Documentation**: 30,000+ words

### Models
- **Whisper base**: 139 MB (ASR)
- **wav2vec2-emotion**: 315 MB (Emotion)
- **Total**: ~454 MB

### Performance
- **ASR**: ~2-3 seconds
- **TTS**: ~1-2 seconds  
- **Emotion**: ~54 seconds (first load only)
- **Full pipeline**: ~5-7 seconds (after warmup)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                 Web Frontend                     │
│              (React - Phase 3)                   │
└───────────────────┬─────────────────────────────┘
                    │ WebSocket + REST
┌───────────────────┴─────────────────────────────┐
│              FastAPI Backend                     │
│  ┌──────────────────────────────────────────┐   │
│  │  REST API (8 endpoints)                  │   │
│  │  WebSocket (real-time streaming)         │   │
│  └──────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────┐   │
│  │  Core Engines:                           │   │
│  │  - ASR (Whisper)                         │   │
│  │  - TTS (gTTS + pyttsx3)                  │   │
│  │  - LLM (5 personalities)                 │   │
│  │  - Emotion Detection (wav2vec2)          │   │
│  │  - Debate Manager                        │   │
│  └──────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────┐   │
│  │  Database (SQLite + SQLAlchemy)          │   │
│  │  - Users, Conversations, Messages, Voices│   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

---

## 📚 Documentation

- **[START_HERE.md](START_HERE.md)** - Project overview
- **[PROJECT_MASTER_PLAN.md](PROJECT_MASTER_PLAN.md)** - 20,000-word master plan
- **[PHASE_1_COMPLETE.md](PHASE_1_COMPLETE.md)** - Phase 1 summary
- **[PHASE_2_COMPLETE.md](PHASE_2_COMPLETE.md)** - Phase 2 summary (THIS!)
- **[PROGRESS_TRACKER.md](PROGRESS_TRACKER.md)** - Detailed progress
- **[CHANGELOG.md](CHANGELOG.md)** - All changes logged
- **[QUICK_START.md](QUICK_START.md)** - Get started fast

---

## 🛠️ Tech Stack

- **Language**: Python 3.14
- **Framework**: FastAPI + Uvicorn
- **Database**: SQLite + SQLAlchemy
- **ML Models**: Whisper, wav2vec2, gTTS
- **Testing**: Manual tests (REST API + WebSocket)
- **Environment**: WSL Ubuntu 26.04

---

## 🎉 Milestones

- [x] ✅ **M1**: First transcription (87% accuracy)
- [x] ✅ **M2**: First TTS output
- [x] ✅ **M3**: Complete conversation loop
- [x] ✅ **M4**: Emotion detection
- [x] ✅ **M5**: Multi-AI debates
- [x] ✅ **M6**: REST API functional
- [x] ✅ **M7**: WebSocket streaming
- [ ] 🚧 **M8**: Web interface (Phase 3)
- [ ] ⏳ **M9**: Voice cloning (Phase 3)
- [ ] ⏳ **M10**: Production deploy (Phase 5)

---

## 🐛 Known Issues

1. Emotion model loading takes ~54 seconds (first use only)
2. gTTS requires internet (pyttsx3 fallback works offline)
3. SQLite has no concurrent writes (fine for dev)

---

## 🤝 Contributing

This is a solo project for now, but feel free to:
- Report bugs
- Suggest features
- Share cool personality ideas
- Contribute voice samples for cloning

---

## 📄 License

MIT License - Use it, modify it, build something crazy!

---

## 🙏 Credits

**Models Used**:
- **Whisper** by OpenAI
- **wav2vec2-emotion** by ehcalabres
- **gTTS** by Pierre-Nicolas Durette

**Built with**:
- FastAPI, SQLAlchemy, PyTorch, Transformers
- Whisper, librosa, pydub, soundfile
- And lots of ☕

---

## 🚀 What's Next?

**Phase 3: Web Frontend + Voice Cloning**
1. Build React frontend with TypeScript
2. WebSocket client for real-time chat
3. Audio recording in browser
4. Integrate voice cloning (RVC)
5. Voice library management UI

**Follow the journey**:
- Check PROGRESS_TRACKER.md for updates
- Read CHANGELOG.md for all changes
- Star the repo if you like it! ⭐

---

**Echo Chamber - Where AI Personalities Come to Life** 🎙️✨

*Built with ❤️ by a human (for now...)*
