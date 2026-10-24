# 🧪 How to Test Echo Chamber - Complete Guide

This guide shows you how to test Echo Chamber using both **manual testing** (easiest) and **automated testing** (more robust).

---

## 🎯 Quick Start: Manual Testing

The easiest way to verify everything works!

### Step 1: Start the Application

**Terminal 1 - Backend (WSL):**
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

**Note:** Use `app.main:app` not `main:app` (main.py is in app/ subdirectory)

**Terminal 2 - Frontend (PowerShell/CMD):**
```bash
cd d:\tts\frontend
npm run dev
```

**Access:** Open http://localhost:3000

---

### Step 2: Test Each Feature

#### ✅ Test 1: Basic Chat (2 minutes)
**Steps:**
1. Open http://localhost:3000
2. See personality selection screen
3. Click "Start Conversation"
4. Chat interface loads
5. Type "Hello" and press Enter
6. Message appears, AI responds

**Expected:** ✅ Chat works, messages send/receive

---

#### ✅ Test 2: Voice Recording (3 minutes)
**Steps:**
1. Click microphone button 🎤
2. Grant microphone permission
3. See "Recording..." indicator
4. Speak for 3 seconds
5. Click stop ⏹️
6. Audio transcribed, AI responds

**Expected:** ✅ Voice recording and transcription work

**Note:** Requires microphone access in browser

---

#### ✅ Test 3: Voice Library (5 minutes)
**Steps:**
1. Click "Voice Library" button
2. Modal opens
3. Click "Upload Voice Sample"
4. Select MP3 file (< 10MB)
5. Upload succeeds, voice appears
6. Click play ▶️ on voice
7. Audio plays
8. Click delete 🗑️, confirm
9. Voice removed

**Expected:** ✅ Upload, playback, delete all work

**Test Files:** Use any MP3 audio file < 10MB

---

#### ✅ Test 4: Debate Arena (5 minutes)
**Steps:**
1. Click "Debate Arena"
2. Modal opens
3. Select 2-3 personalities
4. Topic: "Is AI helpful or harmful?"
5. Rounds: 2
6. Click "Start Debate"
7. Debate runs, messages appear
8. Wait for completion
9. See "New Debate" button

**Expected:** ✅ Debate completes successfully

---

#### ✅ Test 5: Custom Personality (5 minutes)
**Steps:**
1. Click "+ Create New" in personality selector
2. Fill in:
   - Key: `test_ai`
   - Name: `Test AI`
   - Traits: `friendly, helpful`
   - Style: `Casual`
   - Background: `Test`
3. Click "Create"
4. New personality appears
5. Select it, start conversation
6. Chat works with custom personality
7. Click edit ✏️ on personality
8. Change name, click "Update"
9. Name updated

**Expected:** ✅ Create, use, edit custom personality

---

#### ✅ Test 6: Error Handling (2 minutes)
**Steps:**
1. Disconnect from internet
2. Try to send message
3. Error message appears
4. Click ✕ to dismiss
5. Error disappears
6. Reconnect internet

**Expected:** ✅ User-friendly error messages

---

#### ✅ Test 7: Keyboard Navigation (3 minutes)
**Steps:**
1. Press `Tab` repeatedly
2. Focus indicator visible on each element
3. Focus "Start Conversation"
4. Press `Enter`
5. Chat opens
6. `Tab` to message input
7. Type message
8. Press `Enter`
9. Message sends

**Expected:** ✅ All features accessible via keyboard

---

#### ✅ Test 8: Accessibility (Optional - 10 minutes)
**Requirements:** Screen reader (NVDA/JAWS/VoiceOver)

**Steps:**
1. Enable screen reader
2. Navigate through app
3. Listen to button labels
4. Test form inputs
5. Verify status updates

**Expected:** ✅ All elements properly announced

---

### Step 3: Troubleshooting

**Issue: Backend won't start**
```bash
# Check if port 8000 in use
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Use different port
python -m uvicorn backend.main:app --reload --port 8001
```

**Issue: Frontend won't start**
```bash
# Clean install
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

**Issue: WebSocket fails**
- Verify backend running on port 8000
- Check browser console (F12)
- Use http://localhost:3000 (not 127.0.0.1)

**Issue: Microphone not working**
- Grant browser microphone permission
- Check system microphone settings
- Try different browser (Chrome recommended)

---

## 🧪 Automated Testing

For continuous verification and regression testing.

### Step 1: Install Testing Tools

#### Frontend Tests
```bash
cd d:\tts\frontend

# Install dependencies
npm install -D vitest @vitest/ui
npm install -D @testing-library/react @testing-library/jest-dom
npm install -D @testing-library/user-event jsdom jest-axe
```

#### Backend Tests
```bash
cd d:\tts
wsl
cd /mnt/d/tts/backend
source venv/bin/activate

# Install dependencies
pip install pytest pytest-asyncio pytest-cov httpx
```

---

### Step 2: Run Tests

#### Frontend Tests
```bash
cd d:\tts\frontend

# Run tests (watch mode)
npm test

# Run once
npm run test:run

# With UI
npm run test:ui

# With coverage
npm run test:coverage
```

**Expected Output:**
```
✓ src/components/ErrorMessage.test.tsx (3)
✓ src/components/LoadingSpinner.test.tsx (5)

Test Files  2 passed (2)
Tests       8 passed (8)
```

#### Backend Tests
```bash
cd /mnt/d/tts/backend
source venv/bin/activate

# Run all tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test
pytest tests/test_voices.py

# Verbose
pytest -v
```

**Expected Output:**
```
======= test session starts =======
collected 15 items

tests/test_voices.py .....
tests/test_personalities.py ..........

======= 15 passed in 2.34s =======
```

---

### Step 3: What Gets Tested

#### Frontend Unit Tests
- **ErrorMessage**: Rendering, dismiss functionality, types
- **LoadingSpinner**: Sizes, modes, text display
- **Components**: Props, interactions, accessibility

#### Backend Unit Tests
- **API Endpoints**: CRUD operations
- **Voices**: Upload, retrieve, delete
- **Personalities**: Create, update, delete
- **Validation**: File types, data formats

---

## 📋 Test Checklist

Print this for manual testing sessions:

### Core Functionality
- [ ] App loads at http://localhost:3000
- [ ] Personality selection works
- [ ] Start conversation works
- [ ] Send text message works
- [ ] AI responds to messages
- [ ] Voice recording works
- [ ] Voice transcription works
- [ ] Voice library opens
- [ ] Voice upload works
- [ ] Voice preview plays
- [ ] Voice delete works
- [ ] Debate arena opens
- [ ] Debate runs successfully
- [ ] Custom personality creation works
- [ ] Custom personality editing works

### Error Handling
- [ ] Network errors show user-friendly messages
- [ ] File validation works (10MB limit)
- [ ] File type validation works
- [ ] Error messages dismissible
- [ ] Loading states show correctly

### Accessibility
- [ ] All features work with keyboard
- [ ] Focus indicators visible
- [ ] Tab order logical
- [ ] Enter key works for actions
- [ ] Screen reader compatible (if testing)

### Performance
- [ ] Page loads < 2 seconds
- [ ] No lag when typing
- [ ] Smooth animations
- [ ] No console errors (F12)

---

## 🎯 Test Coverage Goals

### Priority Areas
```
Component/Feature      Target   Status
═══════════════════════════════════════
ErrorMessage           90%      ✅ Done
LoadingSpinner         90%      ✅ Done
Voice CRUD             80%      📋 TODO
Personality CRUD       80%      📋 TODO
Chat Component         70%      📋 TODO
WebSocket              60%      📋 TODO
```

### Overall Target
- **Critical paths:** > 80%
- **Overall project:** > 70%

---

## 🚀 CI/CD Testing (Optional)

### GitHub Actions Example
```yaml
name: Tests

on: [push, pull_request]

jobs:
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: cd frontend && npm install
      - run: cd frontend && npm run test:run
      
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: cd backend && pip install -r requirements.txt
      - run: cd backend && pytest
```

---

## 📚 Testing Resources

### Guides
- [Manual Testing Checklist](../docs/TESTING_INFRASTRUCTURE.md)
- [Accessibility Testing](../docs/ACCESSIBILITY.md)
- [Cross-Browser Testing](../docs/CROSS_BROWSER_TESTING.md)

### Tools
- **Vitest**: Frontend unit tests
- **React Testing Library**: Component tests
- **pytest**: Backend tests
- **jest-axe**: Accessibility tests

---

## 🎉 Testing Best Practices

### Do's ✅
- **Test after every change**
- **Use manual testing first** (faster feedback)
- **Write tests for bugs** (prevent regression)
- **Test edge cases** (empty inputs, large files)
- **Check error states** (network errors, validation)

### Don'ts ❌
- **Don't skip manual testing** (automated can't catch everything)
- **Don't test framework code** (focus on your code)
- **Don't ignore console errors** (fix them!)
- **Don't test only happy path** (test failures too)

---

## 📊 Testing Status

### Current State
- **Manual Testing:** ✅ Fully documented
- **Test Infrastructure:** ✅ Set up
- **Example Tests:** ✅ Created (2 components)
- **Full Test Suite:** 📋 TODO (optional)

### Next Steps
1. **Run manual tests** to verify app works
2. **Install testing dependencies** (optional)
3. **Run example tests** to verify setup
4. **Write more tests** for critical paths (optional)

---

## 🎯 Quick Reference

**Start Testing:**
```bash
# Manual: Start servers, open browser
# Automated: npm test (frontend) or pytest (backend)
```

**Check Everything Works:**
```bash
# 1. Chat works
# 2. Voice recording works
# 3. Voice library works
# 4. Debate arena works
# 5. Custom personalities work
```

**Run Automated Tests:**
```bash
# Frontend
cd frontend && npm run test:run

# Backend
cd backend && pytest
```

---

**Testing Status:** ✅ Infrastructure Complete, Examples Ready  
**Manual Testing:** 📋 15-30 minutes for full test  
**Automated Testing:** 🧪 Optional but recommended

🧪 **Testing ensures Echo Chamber works reliably for all users!**
