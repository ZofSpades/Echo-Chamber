# Development Setup Guide

Complete guide for setting up Echo Chamber in a local development environment.

## Table of Contents
- [System Requirements](#system-requirements)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [Configuration](#configuration)
- [Development Workflow](#development-workflow)
- [Troubleshooting](#troubleshooting)

## System Requirements

### Required
- **Python:** 3.9 or higher
- **Node.js:** 18.0 or higher
- **npm:** 9.0 or higher
- **Git:** For version control

### Operating Systems
- Windows 10/11
- macOS 10.15+
- Linux (Ubuntu 20.04+, Debian, Fedora)

### Hardware
- **RAM:** 4GB minimum, 8GB recommended
- **Storage:** 1GB free space
- **Network:** Internet connection for API calls

## Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd tts

# 2. Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys (or use mock mode)

# 3. Frontend setup
cd ../frontend
npm install

# 4. Start development servers
# Terminal 1 (backend):
cd backend
uvicorn app.main:app --reload

# Terminal 2 (frontend):
cd frontend
npm run dev
```

Access the application at http://localhost:5173

## Detailed Setup

### 1. Install Prerequisites

#### Python 3.9+

**Windows:**
- Download from [python.org](https://www.python.org/downloads/)
- Check "Add Python to PATH" during installation
- Verify: `python --version`

**macOS:**
```bash
# Using Homebrew
brew install python@3.11
```

**Linux:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3-pip python3-venv

# Fedora
sudo dnf install python3.11
```

#### Node.js 18+

**Windows/macOS:**
- Download from [nodejs.org](https://nodejs.org/)
- Verify: `node --version` and `npm --version`

**Linux:**
```bash
# Using NodeSource
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

### 2. Clone Repository

```bash
git clone <repository-url>
cd tts
```

### 3. Backend Setup

#### Create Virtual Environment

**Windows:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Key dependencies installed:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation
- `openai` - OpenAI API client
- `anthropic` - Anthropic API client
- `python-multipart` - File upload support

#### Optional: Install Coqui TTS (for voice cloning)

```bash
pip install TTS
```

This is a large package (~2GB). Only install if you need voice cloning.

#### Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your preferred text editor:

```env
# AI Provider (choose one or both)
OPENAI_API_KEY=sk-...        # Get from https://platform.openai.com
# ANTHROPIC_API_KEY=sk-ant-...  # Get from https://console.anthropic.com

# Voice Provider (optional)
VOICE_ENGINE=mock  # Options: mock, elevenlabs, coqui
# ELEVENLABS_API_KEY=...

# Development settings
ENVIRONMENT=development
HOST=localhost
PORT=8000
CORS_ORIGINS=["http://localhost:5173"]
```

**Using mock mode (no API keys needed):**
- Leave API keys commented out
- System will use mock responses for testing
- Perfect for UI development without API costs

### 4. Frontend Setup

```bash
cd ../frontend
npm install
```

**Key dependencies installed:**
- `react` - UI framework
- `typescript` - Type safety
- `vite` - Build tool and dev server
- `axios` - HTTP client

### 5. Verify Setup

#### Test Backend

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -c "import fastapi; print('Backend OK')"
```

#### Test Frontend

```bash
cd frontend
npm run build
```

Should complete without errors.

## Configuration

### Backend Configuration

#### `.env` File Structure

```env
# ==========================================
# AI PROVIDERS (at least one recommended)
# ==========================================

# OpenAI (GPT models)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview  # or gpt-3.5-turbo

# Anthropic (Claude models)
# ANTHROPIC_API_KEY=sk-ant-...
# ANTHROPIC_MODEL=claude-3-sonnet-20240229

# ==========================================
# VOICE PROVIDERS
# ==========================================

VOICE_ENGINE=mock  # mock, elevenlabs, or coqui

# ElevenLabs (high-quality cloud TTS)
# ELEVENLABS_API_KEY=...

# Coqui TTS (local, free, voice cloning)
# Requires: pip install TTS

# ==========================================
# SERVER SETTINGS
# ==========================================

ENVIRONMENT=development
HOST=localhost
PORT=8000
CORS_ORIGINS=["http://localhost:5173"]
```

#### Getting API Keys

**OpenAI:**
1. Create account at https://platform.openai.com
2. Add payment method (pay-as-you-go)
3. Generate API key in API settings
4. Costs: ~$0.01-0.03 per conversation

**Anthropic:**
1. Create account at https://console.anthropic.com
2. Add payment method
3. Generate API key
4. Costs: Similar to OpenAI

**ElevenLabs:**
1. Create account at https://elevenlabs.io
2. Free tier: 10,000 characters/month
3. Get API key from profile settings

### Frontend Configuration

Frontend configuration is in `frontend/vite.config.ts`:

```typescript
export default defineConfig({
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true
      }
    }
  }
})
```

Change ports if needed (also update CORS_ORIGINS in backend).

## Development Workflow

### Starting Development Servers

You'll need two terminal windows:

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload
```

Backend runs at http://localhost:8000
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Frontend runs at http://localhost:5173

### Making Changes

#### Backend Changes
- Edit Python files in `backend/app/`
- Server auto-reloads on file changes
- Check terminal for errors
- Test API endpoints at http://localhost:8000/docs

#### Frontend Changes
- Edit TypeScript/CSS files in `frontend/src/`
- Browser auto-reloads on file changes
- Check browser console for errors

### Project Structure

```
tts/
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   │   ├── routes/       # Route handlers
│   │   │   └── websocket.py  # WebSocket handler
│   │   ├── core/             # Core logic
│   │   │   ├── llm.py        # AI integration
│   │   │   ├── tts.py        # Voice generation
│   │   │   └── config.py     # Configuration
│   │   ├── models/           # Data models
│   │   └── main.py           # FastAPI app
│   ├── requirements.txt      # Python dependencies
│   └── .env                  # Environment config
│
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── types/           # TypeScript types
│   │   ├── App.tsx          # Main component
│   │   └── App.css          # Main styles
│   ├── package.json         # Node dependencies
│   └── vite.config.ts       # Vite configuration
│
└── docs/                    # Documentation
```

### Code Style

**Python (Backend):**
- Follow PEP 8
- Use type hints
- Format with `black` (optional):
  ```bash
  pip install black
  black backend/app
  ```

**TypeScript (Frontend):**
- Use TypeScript strict mode
- Format with Prettier (optional):
  ```bash
  npm install -D prettier
  npm run format
  ```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature

# Make changes and commit
git add .
git commit -m "Add: description of changes"

# Push and create PR
git push origin feature/your-feature
```

## Troubleshooting

### Backend Issues

#### "Module not found" errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Windows: venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### "Port already in use"
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

#### "CORS error" in browser
- Check `CORS_ORIGINS` in `.env` matches frontend URL
- Restart backend after changing `.env`

#### OpenAI API errors
```
Error: RateLimitError
```
- Check API key is valid
- Verify billing is set up
- Check usage limits in OpenAI dashboard

### Frontend Issues

#### "npm install" fails
```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

#### Port 5173 already in use
```bash
# Change port in vite.config.ts
server: {
  port: 3000  // Use different port
}

# Update CORS_ORIGINS in backend .env
```

#### Build errors
```bash
# Clear build cache
rm -rf dist
npm run build
```

### Common Development Issues

#### WebSocket connection fails
- Ensure backend is running
- Check browser console for errors
- Verify WebSocket proxy in `vite.config.ts`

#### Voice playback issues
- Check browser audio permissions
- Try different browser
- Verify audio format support
- Check browser console for errors

#### Mock AI responses not working
- Backend should work without API keys
- Check backend logs for errors
- Verify mock mode in `app/core/llm.py`

### Getting Help

1. **Check logs:**
   - Backend: Terminal running uvicorn
   - Frontend: Browser developer console (F12)

2. **API documentation:**
   - Visit http://localhost:8000/docs
   - Test endpoints directly

3. **Environment check:**
   ```bash
   # Backend
   python --version
   pip list

   # Frontend
   node --version
   npm list
   ```

## Next Steps

- **Testing:** See [TESTING.md](./TESTING.md) for testing procedures
- **Deployment:** See [DEPLOYMENT.md](./DEPLOYMENT.md) for production setup
- **Design System:** See [DESIGN.md](./DESIGN.md) for UI customization

## Development Tips

### Speed Up Development

**Hot Reload:**
- Backend: `--reload` flag auto-restarts on changes
- Frontend: Vite auto-reloads on save

**Mock Mode:**
- Develop UI without API costs
- Fast iteration without waiting for API calls

**API Testing:**
- Use http://localhost:8000/docs
- Test endpoints without frontend

### Performance

**Backend:**
- Use `uvicorn --workers 4` for production testing
- Profile with `cProfile` for bottlenecks

**Frontend:**
- Check bundle size: `npm run build`
- Analyze: `npm run build -- --mode analyze`

### Debugging

**Backend:**
```python
# Add debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend:**
```typescript
// Use React DevTools browser extension
// Add console.log strategically
console.log('Debug:', data);
```

---

For deployment information, see [DEPLOYMENT.md](./DEPLOYMENT.md)  
For testing procedures, see [TESTING.md](./TESTING.md)
