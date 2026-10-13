# Voice Cloning Research

**Date**: December 12, 2026  
**Goal**: Implement voice cloning for Echo Chamber  
**Status**: Research Phase

---

## 🎯 Requirements

### What We Need
1. Clone a voice from 10-30 seconds of audio
2. Use cloned voice for TTS output
3. Store voice models in database
4. Fast inference (< 5 seconds for 10s audio)
5. CPU-compatible (no GPU requirement)
6. High quality output

### Use Cases
- Clone user's own voice
- Clone celebrity/character voices
- Clone different speaking styles
- Personality-matched voices

---

## 🔍 Voice Cloning Approaches

### Option 1: RVC (Retrieval-based Voice Conversion) ⭐
**Pros**:
- State-of-the-art quality
- Good with limited data (10-30s)
- Active community
- Python implementation available

**Cons**:
- Complex training pipeline
- Requires model per voice
- Slower inference (~2-5s)

**Models**:
- RVC v2 (latest)
- Mangio-RVC-Fork
- so-vits-svc

### Option 2: OpenVoice
**Pros**:
- Instant voice cloning (zero-shot)
- No training needed
- Good quality
- Fast inference

**Cons**:
- Newer, less mature
- May need GPU for best quality
- Limited voice control

### Option 3: TorToiSe TTS
**Pros**:
- Excellent quality
- Good with limited data
- Active development

**Cons**:
- Very slow (30s+ for 10s audio)
- Not suitable for real-time

### Option 4: Coqui XTTS
**Pros**:
- Zero-shot voice cloning
- Multi-language
- Fast inference

**Cons**:
- Python 3.11 max (we have 3.14)
- Requires specific dependencies

---

## 🏆 Recommended Approach: Simplified Voice Cloning

For Phase 3, we'll implement a **hybrid approach**:

### Stage 1: Voice Library (Now)
- Upload reference audio samples
- Store in database
- Basic voice profile management

### Stage 2: Voice Selection for TTS (Now)
- Select voice for TTS output
- Use gTTS with pitch/speed modifications
- Voice characteristics mapping

### Stage 3: True Voice Cloning (Future)
- Integrate RVC or OpenVoice
- Train/fine-tune models
- Production-ready cloning

**Why this approach?**
- Get features working now
- Don't block on complex ML setup
- Can upgrade to true cloning later
- Python 3.14 compatibility

---

## 📋 Implementation Plan

### Phase 3A: Voice Library (This Session)
```python
# 1. Voice Profile Model (already have in DB)
class Voice:
    id: UUID
    user_id: UUID
    name: str
    description: str
    reference_audio_path: str
    tags: str
    language: str
    gender: str
    
# 2. Upload API endpoint
POST /api/v1/voices/
  - Upload audio file
  - Extract voice characteristics
  - Save to database
  
# 3. List/Get/Delete endpoints
GET /api/v1/voices/
GET /api/v1/voices/{id}
DELETE /api/v1/voices/{id}

# 4. Use voice for TTS
POST /api/v1/conversations/{id}/respond
  - Add voice_id parameter
  - Apply voice characteristics to TTS
```

### Phase 3B: Voice Characteristics (This Session)
```python
# Extract from audio:
- Pitch (Hz)
- Speaking rate (words/min)
- Energy levels
- Fundamental frequency
- Formant frequencies (optional)

# Apply to TTS:
- Adjust pitch
- Adjust speed
- Adjust volume
```

### Phase 3C: Advanced Cloning (Future Phase)
```python
# Option 1: RVC Integration
- Train RVC model per voice
- Save model weights
- Use for TTS output

# Option 2: OpenVoice Integration
- Zero-shot cloning
- No training needed
- Real-time inference
```

---

## 🛠️ Technical Stack

### For Voice Library (Now)
```python
# Audio Analysis
- librosa (pitch, tempo, energy)
- soundfile (audio I/O)
- numpy (processing)

# TTS Modification
- pydub (pitch shift, speed change)
- gTTS (base synthesis)
```

### For True Cloning (Future)
```python
# RVC
- fairseq
- pyworld
- praat-parselmouth

# OpenVoice
- openvoice package
- faster-whisper
```

---

## 🎨 UI Components Needed

### Voice Library Page
```
┌─────────────────────────────────────┐
│  🎙️ Voice Library                   │
├─────────────────────────────────────┤
│                                     │
│  [+ Upload New Voice]               │
│                                     │
│  ┌───────────────────────┐         │
│  │ 🗣️ My Voice            │         │
│  │ Reference: 15s         │         │
│  │ [Preview] [Delete]     │         │
│  └───────────────────────┘         │
│                                     │
│  ┌───────────────────────┐         │
│  │ 🎭 Morgan Freeman      │         │
│  │ Reference: 20s         │         │
│  │ [Preview] [Delete]     │         │
│  └───────────────────────┘         │
│                                     │
└─────────────────────────────────────┘
```

### Voice Selector in Chat
```
┌─────────────────────────────────────┐
│  Personality: Comedian              │
│  Voice: [🗣️ My Voice ▼]             │
├─────────────────────────────────────┤
│  [Chat messages...]                 │
└─────────────────────────────────────┘
```

---

## 📊 Database Schema (Already Exists!)

```sql
CREATE TABLE voices (
    id UUID PRIMARY KEY,
    user_id UUID,
    name VARCHAR(100),
    description TEXT,
    reference_audio_path VARCHAR(500),
    model_path VARCHAR(500),  -- for future RVC models
    tags VARCHAR(500),
    is_public BOOLEAN,
    language VARCHAR(10),
    gender VARCHAR(20),
    age_range VARCHAR(20),
    created_at TIMESTAMP
)
```

---

## 🎯 This Session Goals

1. ✅ Create voice upload API endpoint
2. ✅ Create voice list/get/delete endpoints
3. ✅ Add audio analysis (pitch, tempo)
4. ✅ Create VoiceLibrary UI component
5. ✅ Add voice selector to Chat
6. ✅ Integrate voice with TTS output

---

## 🚀 Future Enhancements

### Short Term
- Voice preview (play reference audio)
- Voice editing (rename, update description)
- Voice sharing (make public)
- Voice tags/categories

### Medium Term
- RVC model training
- Voice similarity search
- Voice mixing (combine characteristics)
- Voice presets (celebrity voices)

### Long Term
- Real-time voice conversion
- Voice emotion control
- Voice age/gender transformation
- Voice style transfer

---

## 📝 Notes

- Keep it simple for now (voice library + basic TTS modification)
- Can upgrade to true cloning later (RVC/OpenVoice)
- Focus on UX and integration first
- Python 3.14 compatibility is priority

---

**Decision**: Start with Voice Library + Basic TTS modification, upgrade to RVC later.

**Next**: Implement voice upload API endpoint!
