# 🚀 Quick Start Guide

**Get Echo Chamber running in 5 minutes!**

---

## Prerequisites

- **WSL Ubuntu** (or Linux)
- **Python 3.14+**
- **Node.js 18+**
- **2GB free disk space**

---

## Installation

### 1. Clone Repository
```bash
git clone <repo-url>
cd tts
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (takes ~5 minutes)
pip install -r requirements.txt

# Initialize database
python -m app.database
```

### 3. Frontend Setup
```bash
cd ../frontend

# Install dependencies (takes ~3 minutes)
npm install
```

---

## Running the App

### Start Both Servers

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Wait for: `✓ API ready!`

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev
```

Wait for: `➜ Local: http://localhost:3000/`

### Open in Browser

**Frontend**: http://localhost:3000  
**API Docs**: http://localhost:8000/docs

---

## First Conversation

1. **Choose Personality**: Click on a personality card (try Comedian!)
2. **Start**: Click "Start Conversation" button
3. **Wait**: WebSocket connects (~2 seconds)
4. **Chat**: Type a message and hit Enter
5. **Listen**: AI responds with text + audio

**Example messages**:
- "Tell me a joke about programming"
- "What's the meaning of life?"
- "Give me motivation to work out"
- "Explain quantum physics simply"

---

## Testing Backend

```bash
cd backend
source venv/bin/activate

# Test REST API (8 endpoints)
python test_api.py

# Test WebSocket (real-time chat)
python test_websocket.py

# Test individual components
python test_tts.py          # Text-to-speech
python test_asr.py          # Speech recognition
python test_emotion.py      # Emotion detection
python test_debate.py       # Multi-AI debates
```

---

## Available Personalities

1. **Assistant** 🤖 - Helpful, friendly, concise
2. **Future You (2034)** 🔮 - Wise, reflective, uses hindsight
3. **Coach** 💪 - Energetic, motivational
4. **Philosopher** 🧠 - Thoughtful, questioning
5. **Comedian** 😂 - Funny, sarcastic, witty

---

## API Endpoints

### REST API
```
GET  /health                                    # Health check
GET  /api/v1/personalities                      # List personalities
POST /api/v1/conversations/                     # Create conversation
GET  /api/v1/conversations/                     # List conversations
GET  /api/v1/conversations/{id}                 # Get conversation
POST /api/v1/conversations/{id}/respond         # Send message
POST /api/v1/conversations/{id}/transcribe      # Upload audio
```

### WebSocket
```
ws://localhost:8000/ws/conversation/{id}

Send: { "type": "text", "data": "Hello!" }
Receive: { "type": "response", "data": { "text": "...", ... } }
```

---

## Troubleshooting

### Backend won't start
```bash
# Check Python version
python3 --version  # Should be 3.14+

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Frontend won't start
```bash
# Check Node version
node --version  # Should be 18+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### WebSocket timeout
- **Cause**: Emotion model loading (~54 seconds first time)
- **Solution**: Wait for models to load, then try again
- **Prevention**: Pre-loaded on subsequent requests

### No audio playing
- **Cause**: Browser autoplay policy
- **Solution**: User interaction required first
- **Workaround**: Click anywhere on page, then try again

### "Connection refused"
- **Cause**: Backend not running
- **Solution**: Start backend first, then frontend

---

## Project Structure

```
tts/
├── backend/          # Python FastAPI backend
│   ├── app/         # Application code
│   ├── venv/        # Virtual environment
│   └── test_*.py    # Test scripts
├── frontend/         # React TypeScript frontend
│   ├── src/         # Source code
│   └── package.json # Dependencies
└── data/            # Audio files and models
```

---

## Development Tips

### Hot Reload
- **Frontend**: Vite HMR - changes appear instantly
- **Backend**: Restart server manually (or use `--reload` flag)

### Debugging
- **Backend**: Check terminal for errors
- **Frontend**: Open browser DevTools (F12)
- **WebSocket**: Monitor Network tab → WS

### Database
- **Location**: `echo_chamber.db` (SQLite)
- **Reset**: Delete file and run `python -m app.database`
- **Inspect**: Use SQLite browser or CLI

---

## Next Steps

After getting it running:
1. Try all 5 personalities
2. Test audio responses
3. Check API docs at http://localhost:8000/docs
4. Read [PHASE_3_STARTED.md](PHASE_3_STARTED.md) for roadmap
5. Start adding features!

---

## Documentation

- **[README.md](README.md)** - Project overview
- **[CURRENT_STATUS.md](CURRENT_STATUS.md)** - What's working now
- **[PROJECT_MASTER_PLAN.md](PROJECT_MASTER_PLAN.md)** - Full roadmap
- **[PHASE_1_COMPLETE.md](PHASE_1_COMPLETE.md)** - Foundation
- **[PHASE_2_COMPLETE.md](PHASE_2_COMPLETE.md)** - Backend API
- **[PHASE_3_STARTED.md](PHASE_3_STARTED.md)** - Frontend

---

## Support

**Issues?** Check:
1. Terminal output for errors
2. Browser console (F12)
3. Known issues in CURRENT_STATUS.md
4. Test scripts output

**Still stuck?** Create an issue with:
- Error message
- Steps to reproduce
- OS and versions
- Screenshots

---

**Happy coding!** 🎉

Built with ❤️ and ☕  
**Echo Chamber** - Where AI Personalities Come to Life 🎙️✨
