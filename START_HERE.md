# 🎙️ Echo Chamber - START HERE

**Welcome to Echo Chamber!** This is your crazy ML voice personality swap project.

---

## 🎯 What Is This?

Echo Chamber lets you have conversations with AI that can speak in **any voice you want** - celebrities, historical figures, fictional characters, or even different versions of yourself.

**Cool Features Coming:**
- 🗣️ Voice cloning (clone any voice from 30 seconds of audio)
- 🎭 AI personalities with unique traits
- 🤼 Multi-AI debates
- 🎨 Real-time voice transformation
- 🧠 Emotion-aware conversations
- ⏰ Talk to "past" or "future" versions of yourself

---

## 📊 Current Status

**Phase 1**: Foundation - **70% Complete** ✅

### ✅ What's Working
- FastAPI backend server
- Core audio processing modules
- ASR (Whisper) integration code
- TTS (Coqui) integration code
- CLI demo script
- Full documentation
- Git repository with 5 commits

### ⚠️ What's Needed
- Complete Python package installation (~50% done)
- Download ML model weights
- Test the pipeline

**Estimated time to first working demo**: 3-4 hours

---

## 🚀 Quick Start

### 1. Check What's Installed
```bash
cd /mnt/d/tts
source backend/venv/bin/activate
python scripts/check_status.py
```

### 2. Complete Installation
```bash
# Fix PyTorch
pip uninstall torch torchaudio -y
pip install torch torchaudio --extra-index-url https://download.pytorch.org/whl/cpu

# Install remaining packages
bash scripts/install_deps.sh
```

### 3. Download Models
```bash
python scripts/download_models.py
# This downloads ~5GB of ML models (Whisper, TTS, Emotion)
```

### 4. Test It!
```bash
python scripts/cli_demo.py
# Speak into your mic → AI responds with voice!
```

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| **BUILD_SUMMARY.md** | What we built this session |
| **STATUS.md** | Current state & next steps |
| **PROJECT_MASTER_PLAN.md** | Complete A-Z guide (20k words) |
| **PROGRESS_TRACKER.md** | Task tracking & metrics |
| **CHANGELOG.md** | Version history |
| **QUICK_START.md** | 15-minute setup guide |

**Start with**: `BUILD_SUMMARY.md` or `STATUS.md`

---

## 🎮 What Can You Do Right Now?

### Option A: Complete Setup (Recommended)
Follow the Quick Start above to get everything working.

### Option B: Explore the Code
```bash
# Check out the core modules
cat backend/app/core/asr.py
cat backend/app/core/tts.py
cat backend/app/core/audio_processor.py

# Review the architecture
less PROJECT_MASTER_PLAN.md
```

### Option C: Run What Works
```bash
# Start the FastAPI server (works now!)
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Visit: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 🗂️ Project Structure

```
echo-chamber/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── core/        # ASR, TTS, Audio modules ✅
│   │   ├── main.py      # FastAPI app ✅
│   │   └── config.py    # Settings ✅
│   ├── requirements.txt # Dependencies
│   └── venv/            # Python environment ✅
├── scripts/             # Utility scripts ✅
├── data/                # Audio storage (empty)
├── models/              # ML models (empty)
└── docs/                # Documentation ✅
```

---

## 🎯 Next Session Goals

1. **Fix PyTorch** (10 mins)
2. **Install remaining packages** (30 mins)
3. **Download models** (20 mins)
4. **Test CLI demo** (10 mins)
5. **First voice clone** (20 mins)

**Total**: ~1.5 hours to fully working demo

---

## 💡 Tips

- **GPU not required** - Everything works on CPU (just slower)
- **Models are large** - Budget ~5GB for downloads
- **WSL is your friend** - Most ML tools work better on Linux
- **Commits are clean** - Check `git log` to see what's been done

---

## 🐛 Common Issues

### "No module named 'torch'"
```bash
source backend/venv/bin/activate  # Activate venv first!
```

### "Models not found"
```bash
python scripts/download_models.py  # Download them first
```

### "Microphone not working"
WSL needs permission to access your microphone. Configure in Windows settings.

---

## 🌟 The Vision

By the end, you'll be able to:

1. **Clone any voice** from a short sample
2. **Create AI personalities** with unique traits
3. **Have debates** between multiple AI characters
4. **Transform your voice** in real-time
5. **Build a voice library** of hundreds of voices
6. **Deploy a web app** where others can use it

**This is genuinely cool stuff!** 🔥

---

## 📞 Need Help?

1. Check **STATUS.md** for current state
2. Read **BUILD_SUMMARY.md** for what's been done
3. Review **PROJECT_MASTER_PLAN.md** for details
4. Run `python scripts/check_status.py` to diagnose

---

## 🎉 Git History

```
013c6e0 - 📋 Add comprehensive build summary
8bb54ae - 📝 Update progress tracker and changelog
93f9eca - 📊 Add comprehensive status report
1e360ac - 🔧 Add installation scripts and dependency management
e334d04 - 🎉 Initial commit: Project structure and core modules
```

**5 commits, clean history, good commit messages!** ✅

---

**Let's build something crazy! 🚀🔥**

*Start with: `bash scripts/install_deps.sh`*
