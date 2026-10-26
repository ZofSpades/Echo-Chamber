# 🚀 Phase 5 Setup Guide - Real AI + Voice Cloning

**Status:** Phase 5 Implementation Complete! 🎉  
**What's New:**
- ✅ Real AI integration (OpenAI & Anthropic)
- ✅ Conversation context management
- ✅ Personality-aware prompts
- ✅ Voice cloning with Coqui TTS

---

## 🎯 Quick Start (5 Minutes)

### Option 1: Real AI with OpenAI (Recommended)

```bash
# 1. Get API key from OpenAI
https://platform.openai.com/api-keys

# 2. Install OpenAI SDK
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install openai==1.6.1

# 3. Configure environment
cp .env.example .env
nano .env  # or edit with any text editor

# Add these lines:
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini  # Cheapest, good quality

# 4. Restart backend
python -m uvicorn app.main:app --reload --port 8000

# 5. Test in app - you now have real AI! 🧠
```

**Cost:** ~$0.15 per 1M tokens (~$5-10/month for typical usage)

---

### Option 2: Real AI with Anthropic Claude

```bash
# 1. Get API key from Anthropic
https://console.anthropic.com/

# 2. Install Anthropic SDK
pip install anthropic==0.8.1

# 3. Configure environment
nano .env

# Add these lines:
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
LLM_MODEL=claude-3-5-sonnet-20241022

# 4. Restart and test
```

**Cost:** ~$3 per 1M tokens (~$10-20/month for typical usage)

---

## 🎙️ Voice Cloning Setup

### Install Coqui TTS

```bash
# 1. Install TTS library (WARNING: Large download ~2-5GB)
cd backend
source venv/bin/activate
pip install TTS==0.22.0

# 2. Download model (one-time, automatic on first use)
# This happens automatically when you first use voice cloning

# 3. Configure environment
nano .env

# Enable voice cloning:
TTS_ENGINE=coqui
TTS_ENABLE_VOICE_CLONING=true

# 4. Restart backend
python -m uvicorn app.main:app --reload --port 8000

# 5. Test voice cloning:
# - Upload a voice sample in Voice Library
# - Start a conversation
# - The AI will speak with that voice! 🎙️
```

**Requirements:**
- 8GB+ RAM recommended
- GPU optional (CPU works but slower)
- 5-10 GB disk space for models

---

## 🧪 Testing Real AI

### Test 1: Basic Conversation
```
You: Hello! Who are you?
AI: Hi! I'm [Personality Name]. [Responds with traits and background]

You: What's the meaning of life?
AI: [Gives thoughtful, personality-appropriate response]

You: Remember what I just asked?
AI: Yes, you asked about the meaning of life. [Shows context awareness]
```

✅ **Expected:** Intelligent, context-aware responses

---

### Test 2: Personality Traits
```
# Select "Future You (2034)" personality
You: What should I do with my career?
AI: [Responds with wisdom and hindsight, reflecting Future You's traits]

# Switch to "The Comedian"
You: What should I do with my career?
AI: [Responds with humor and jokes, completely different style]
```

✅ **Expected:** Responses match personality traits

---

### Test 3: Voice Cloning
```
# 1. Upload your voice sample (10-30 second clip)
# 2. Start conversation with any personality
# 3. AI responds in YOUR voice! 🤯
```

✅ **Expected:** TTS sounds similar to your uploaded voice

---

## ⚙️ Configuration Options

### LLM Providers

**Mock (Default - No Cost)**
```bash
LLM_PROVIDER=mock
# Pattern-based responses, no API needed
```

**OpenAI (Recommended)**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini  # Options: gpt-4o-mini, gpt-4o, gpt-3.5-turbo
```

**Anthropic Claude**
```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
LLM_MODEL=claude-3-5-sonnet-20241022
```

**Local (Free but needs GPU)**
```bash
LLM_PROVIDER=local
# Coming soon: Ollama integration
```

---

### TTS Engines

**gTTS (Default - No Voice Cloning)**
```bash
TTS_ENGINE=gtts
TTS_ENABLE_VOICE_CLONING=false
```

**Coqui TTS (Voice Cloning)**
```bash
TTS_ENGINE=coqui
TTS_ENABLE_VOICE_CLONING=true
# Requires: pip install TTS
```

**pyttsx3 (Offline)**
```bash
TTS_ENGINE=pyttsx3
TTS_ENABLE_VOICE_CLONING=false
```

---

## 💰 Cost Breakdown

### OpenAI Pricing
- **gpt-4o-mini:** $0.15 per 1M input tokens, $0.60 per 1M output
  - ~100,000 messages for $10
  - **Recommended for most users**
  
- **gpt-4o:** $5.00 per 1M input tokens, $15.00 per 1M output
  - Best quality, more expensive
  - ~10,000 messages for $10

### Anthropic Pricing
- **claude-3-5-sonnet:** $3.00 per 1M input tokens, $15.00 per 1M output
  - ~30,000 messages for $10
  - Excellent for conversations

### TTS (Coqui)
- **Free!** Runs locally
- Requires disk space and RAM

### Estimated Monthly Costs
- **Light use** (100 conversations/month): $2-5
- **Medium use** (500 conversations/month): $10-20
- **Heavy use** (2000 conversations/month): $30-50

---

## 🔧 Troubleshooting

### OpenAI API Not Working

**Issue:** "OpenAI error: Incorrect API key"
```bash
# Check API key
cat .env | grep OPENAI_API_KEY

# Verify key is valid:
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# If invalid, get new key from:
https://platform.openai.com/api-keys
```

---

### Coqui TTS Installation Fails

**Issue:** "Could not install TTS"
```bash
# Try installing dependencies first
# Ubuntu/Debian:
sudo apt-get install espeak-ng libsndfile1

# Then install TTS:
pip install TTS==0.22.0

# If still fails, use gTTS instead:
# Edit .env:
TTS_ENGINE=gtts
TTS_ENABLE_VOICE_CLONING=false
```

---

### Voice Cloning Not Working

**Issue:** "Voice cloning failed, falling back to gTTS"

**Check:**
1. Is Coqui TTS installed?
   ```bash
   python -c "from TTS.api import TTS; print('TTS installed!')"
   ```

2. Is voice cloning enabled?
   ```bash
   grep TTS_ENABLE_VOICE_CLONING .env
   # Should show: TTS_ENABLE_VOICE_CLONING=true
   ```

3. Did you upload a voice sample?
   - Go to Voice Library
   - Upload 10-30 second audio clip
   - Verify it appears in list

4. Check logs:
   ```bash
   # Look for TTS initialization message
   # Should say: "Voice cloning ENABLED"
   ```

---

### Out of Memory Error

**Issue:** "Killed" or "Out of memory" when using Coqui TTS

**Solutions:**
1. **Close other applications**
2. **Reduce model size** (edit tts.py, use smaller model)
3. **Use gTTS instead:**
   ```bash
   TTS_ENGINE=gtts
   TTS_ENABLE_VOICE_CLONING=false
   ```

---

## 📊 Feature Comparison

| Feature | Mock | gTTS | Coqui TTS | OpenAI | Anthropic |
|---------|------|------|-----------|--------|-----------|
| **AI Intelligence** | ❌ Pattern | ❌ N/A | ❌ N/A | ✅ Yes | ✅ Yes |
| **Context Memory** | ❌ No | ❌ N/A | ❌ N/A | ✅ Yes | ✅ Yes |
| **Personalities** | ⚠️ Limited | ❌ N/A | ❌ N/A | ✅ Yes | ✅ Yes |
| **Voice Cloning** | ❌ No | ❌ No | ✅ Yes | ❌ N/A | ❌ N/A |
| **Cost** | Free | Free | Free | Paid | Paid |
| **Internet Required** | No | Yes | No | Yes | Yes |
| **Quality** | Low | Medium | High | Excellent | Excellent |

**Recommended Combo:** OpenAI (gpt-4o-mini) + Coqui TTS

---

## 🎯 Next Steps

### After Setup
1. ✅ Test real AI conversations
2. ✅ Upload voice samples
3. ✅ Test voice cloning
4. ✅ Create custom personalities
5. ✅ Test debate arena with real AI

### Advanced
1. Fine-tune personality prompts
2. Adjust conversation history length
3. Try different LLM models
4. Optimize voice cloning quality
5. Deploy to production

---

## 📚 Additional Resources

**API Documentation:**
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Anthropic API Docs](https://docs.anthropic.com/)
- [Coqui TTS Docs](https://docs.coqui.ai/)

**Guides:**
- `WHATS_NEXT.md` - Phase 5 roadmap
- `DEPLOYMENT.md` - Production deployment
- `TESTING_QUICK_START.md` - Testing guide

---

## ✨ What's New in Phase 5

### Conversation Context 🧠
```python
# Backend automatically tracks conversation history
# Each conversation has its own context
# Last 10 messages are remembered
# Personalities are injected into system prompts
```

**How it works:**
1. User sends message → stored in history
2. LLM receives: system prompt + last 10 messages
3. Response generated → added to history
4. Next message has full context!

---

### Personality Integration 🎭
```python
# System prompt generation (automatic)
system_prompt = f"""You are {personality.name}.

Traits: {personality.traits}
Style: {personality.speaking_style}
Background: {personality.background}

Respond in character matching these traits."""
```

**Result:** AI actually behaves like the personality!

---

### Voice Cloning 🎙️
```python
# If voice sample uploaded:
tts.synthesize(
    text="Hello, this is my voice!",
    voice_name="my_voice",  # Uses your uploaded sample
    output_path="output.wav"
)
# Output sounds like YOU! 🤯
```

**How it works:**
1. Upload 10-30 second voice sample
2. Coqui TTS analyzes voice characteristics
3. When generating speech, it mimics your voice
4. Result: AI speaks with your voice!

---

## 🎉 Congratulations!

You've completed Phase 5! Echo Chamber now has:
- ✅ Real AI intelligence (GPT-4 or Claude)
- ✅ Conversation context and memory
- ✅ Personality-aware responses
- ✅ Voice cloning (optional)

**Total Progress:** 100% complete! 🎊

---

## 🤔 Need Help?

**Issues:**
- Check `docs/BACKEND_TROUBLESHOOTING.md`
- Review logs: `backend/logs/echochamber.log`
- Test with mock first, then add real AI

**Questions:**
- Read `WHATS_NEXT.md` for detailed explanations
- Check `.env.example` for all configuration options
- Review `DEPLOYMENT.md` for production setup

---

**Setup Status:** ✅ Complete  
**Documentation:** ✅ Comprehensive  
**Next:** Deploy and enjoy your intelligent voice AI! 🚀
