# Echo Chamber - Quick Start Guide

## 🚀 Get Up and Running in 15 Minutes

---

## Prerequisites Check

✅ **You Have:**
- Python 3.10+ (we detected 3.14.4 ✓)
- WSL2 Ubuntu (we're using it ✓)
- ~5GB free disk space for models

⚠️ **You Need:**
- PyTorch with CUDA support (for GPU acceleration)
- ffmpeg for audio processing
- PostgreSQL (optional for now)

---

## Step 1: Install System Dependencies (2 minutes)

```bash
# In WSL
sudo apt update
sudo apt install -y ffmpeg libsndfile1 portaudio19-dev
```

---

## Step 2: Install Python Dependencies (5 minutes)

We've already set up the venv. Now install packages:

```bash
cd /mnt/d/tts/backend
source venv/bin/activate
pip install -r requirements.txt
```

**Note:** This will take 5-10 minutes as it downloads PyTorch and other ML libraries.

---

## Step 3: Download Models (10 minutes)

```bash
# From the venv
python ../scripts/download_models.py
```

This downloads:
- Whisper (medium) - ~1.5GB
- Coqui TTS XTTS-v2 - ~2GB  
- Emotion Recognition - ~1GB

**Total:** ~4-5GB download

---

## Step 4: Test Installation (1 minute)

```bash
python ../scripts/test_installation.py
```

This verifies everything is working.

---

## Step 5: Run Your First Demo! 🎉

```bash
python ../scripts/cli_demo.py
```

**What you can do:**
1. **Record and transcribe** - Speak into your mic, get text
2. **Text-to-speech** - Type text, hear AI voice
3. **Full conversation** - Speak → AI transcribes → AI responds → AI speaks back!

---

## Common Issues

### GPU Not Detected
If you don't have NVIDIA GPU, the system will use CPU (slower but works).

### "No module named 'XXX'"
```bash
source venv/bin/activate  # Make sure venv is active
pip install -r requirements.txt
```

### Models Not Downloading
Check your internet connection. Models are large (4-5GB total).

### Microphone Not Working
Make sure WSL has access to your microphone. You may need to configure this in Windows settings.

---

## What's Next?

After the CLI demo works:

1. **Try Voice Cloning**
   - Record 30 seconds of your voice
   - Clone it and have AI speak in your voice

2. **Start the Web Interface**
   - Run `uvicorn app.main:app --reload`
   - Open `http://localhost:8000`

3. **Create AI Personalities**
   - Define personalities with traits
   - Have conversations with different characters

4. **Multi-AI Debates**
   - Set up 2-3 AI personalities
   - Watch them debate a topic

---

## Need Help?

Check these files:
- `PROJECT_MASTER_PLAN.md` - Complete technical documentation
- `PROGRESS_TRACKER.md` - Current development status
- `CHANGELOG.md` - What's been built

---

**Let's build something crazy! 🔥**
