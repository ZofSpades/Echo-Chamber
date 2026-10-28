# 🧪 Testing Guide

Complete testing guide for Echo Chamber.

---

## 📋 Table of Contents

- [Manual Testing](#manual-testing)
- [Automated Testing](#automated-testing)
- [Testing Checklist](#testing-checklist)
- [Common Issues](#common-issues)

---

## 🎯 Manual Testing

### Prerequisites

**Start the application:**
```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev

# Access: http://localhost:3000
```

---

### Test 1: Basic Chat (3 minutes)

**Steps:**
1. Open http://localhost:3000
2. See personality selection screen
3. Select "AI Assistant" personality
4. Click "Start Conversation"
5. Type "Hello, how are you?"
6. Press Enter or click Send
7. AI responds with a message

**Expected:**
- ✅ Chat interface loads
- ✅ Message appears in chat
- ✅ AI responds (mock or real depending on config)
- ✅ Conversation flows smoothly

**With Real AI (if configured):**
- AI gives intelligent, context-aware responses
- AI remembers previous messages in conversation

---

### Test 2: Voice Recording (3 minutes)

**Prerequisites:** Microphone connected and working

**Steps:**
1. In chat interface, click microphone button 🎤
2. Grant microphone permission when prompted
3. See "Recording..." indicator
4. Speak clearly: "What is artificial intelligence?"
5. Click stop button
6. Audio uploads to backend
7. Text transcription appears
8. AI responds

**Expected:**
- ✅ Browser requests microphone permission
- ✅ Recording indicator shows
- ✅ Speech is transcribed to text
- ✅ AI responds to transcribed message

**Common Issues:**
- If no transcription: Check microphone permissions
- If no response: Check backend logs

---

### Test 3: Voice Library (5 minutes)

**Steps:**
1. Click "🗣️ Voice Library" button in header
2. Modal opens
3. Click "Upload Voice Sample"
4. Select an MP3 or WAV file (< 10MB, 10-30 seconds recommended)
5. File uploads successfully
6. Voice appears in list with:
   - Name
   - Duration
   - Analysis data (pitch, tempo, energy)
7. Click play button ▶️ on voice
8. Audio plays back
9. Click delete button 🗑️
10. Confirm deletion
11. Voice removed from list

**Expected:**
- ✅ Upload succeeds
- ✅ Audio analysis shows data
- ✅ Playback works (can pause/play)
- ✅ Delete removes voice

**File Requirements:**
- Format: MP3, WAV, OGG, WebM, M4A, FLAC
- Size: Max 10MB
- Duration: 10-30 seconds recommended

---

### Test 4: Custom Personalities (5 minutes)

**Steps:**
1. On personality selection screen, click "+ Create New"
2. Modal opens with form
3. Fill in:
   - **Key:** `test_personality` (unique identifier)
   - **Name:** `Test Bot`
   - **Description:** `A friendly test personality`
   - **Traits:** `helpful, friendly, concise`
   - **Speaking Style:** `Clear and friendly`
   - **Background:** `A test AI assistant`
4. Click "Create"
5. New personality appears in grid
6. Select it and start conversation
7. Have a conversation
8. Return to selection, click edit ✏️ icon
9. Change name to "Updated Test Bot"
10. Click "Update"
11. Changes saved
12. Click delete 🗑️ icon
13. Confirm deletion
14. Personality removed

**Expected:**
- ✅ All CRUD operations work (Create, Read, Update, Delete)
- ✅ Form validation works
- ✅ Changes persist across page reloads

---

### Test 5: Debate Arena (5 minutes)

**Steps:**
1. Click "🎭 Debate Arena" button in header
2. Modal opens
3. Select 2-3 personalities (e.g., "Philosopher" and "Comedian")
4. Enter topic: "Is technology making us smarter or dumber?"
5. Set rounds: 2
6. Click "Start Debate"
7. Debate begins
8. Messages appear sequentially
9. Each personality takes turns
10. Debate completes after 2 rounds
11. "Start New Debate" button appears

**Expected:**
- ✅ Debate format works
- ✅ Personalities take turns
- ✅ Rounds complete correctly

**Note:**
- With mock AI: Responses are generic
- With real AI: Actual debate with arguments

---

### Test 6: Keyboard Navigation (3 minutes)

**Steps:**
1. Press `Tab` from page load
2. Focus indicator visible on each element
3. Navigate through:
   - Personality cards
   - "Start Conversation" button
   - Header buttons
4. Press `Enter` on "Start Conversation"
5. Chat opens
6. `Tab` to message input
7. Type message
8. Press `Enter` to send
9. `Tab` to microphone button
10. Press `Space` to start recording
11. Press `Space` to stop

**Expected:**
- ✅ All elements reachable via keyboard
- ✅ Focus indicator visible (blue outline)
- ✅ Enter/Space activates buttons
- ✅ Tab order is logical

---

### Test 7: Responsive Design (3 minutes)

**Steps:**
1. Open browser DevTools (F12)
2. Click device toolbar icon (phone icon)
3. Test on:
   - **iPhone 12** (390×844) - Mobile
   - **iPad** (768×1024) - Tablet
   - **Desktop** (1920×1080) - Desktop
4. Check:
   - Layout adapts correctly
   - All buttons accessible
   - Text readable
   - No horizontal scrolling
   - Touch targets big enough

**Expected:**
- ✅ Responsive on all screen sizes
- ✅ No layout breaks
- ✅ All features usable

---

### Test 8: Error Handling (2 minutes)

**Test Network Errors:**
1. Stop backend server
2. Try to send a message
3. Error toast appears with clear message
4. Click × to dismiss
5. Error disappears
6. Restart backend
7. Can send messages again

**Test File Validation:**
1. Try to upload file > 10MB
2. Error: "File too large"
3. Try to upload .txt file
4. Error: "Invalid file type"

**Expected:**
- ✅ User-friendly error messages
- ✅ No technical jargon
- ✅ Clear action to fix
- ✅ Errors are dismissible

---

## 🤖 Automated Testing

### Backend Tests

**Run all tests:**
```bash
cd backend
source venv/bin/activate
pytest
```

**Run with coverage:**
```bash
pytest --cov=app --cov-report=html
# View: open htmlcov/index.html
```

**Run specific test:**
```bash
pytest tests/test_api_personalities.py -v
```

**Current tests:**
- `test_api_personalities.py` - 13 tests for personality CRUD API

---

### Frontend Tests

**Prerequisites:**
```bash
cd frontend
npm install -D vitest @vitest/ui @testing-library/react @testing-library/jest-dom jsdom
```

**Run tests:**
```bash
# Watch mode (interactive)
npm test

# Run once
npm run test:run

# With UI
npm run test:ui

# With coverage
npm run test:coverage
```

**Current tests:**
- `ErrorMessage.test.tsx` - 3 tests
- `LoadingSpinner.test.tsx` - 5 tests
- `AudioWaveform.test.tsx` - 6 tests

**Total: 14 frontend tests**

---

## ✅ Testing Checklist

### Essential Tests (Must Pass)

**UI/UX:**
- [ ] App loads without errors
- [ ] Personality selection works
- [ ] Can start conversation
- [ ] Messages send and receive
- [ ] Voice library opens
- [ ] No console errors (F12)

**Voice Features:**
- [ ] Can upload voice sample
- [ ] Can preview voice (play/pause)
- [ ] Can delete voice
- [ ] File validation works (10MB, audio only)

**Keyboard Navigation:**
- [ ] Can navigate with Tab
- [ ] Focus indicator visible
- [ ] Enter/Space activates buttons
- [ ] Can use app without mouse

**Error Handling:**
- [ ] Network errors show user-friendly messages
- [ ] File errors show clear guidance
- [ ] Errors can be dismissed

---

### Optional Tests (Nice to Have)

**Advanced Features:**
- [ ] Voice recording transcribes correctly
- [ ] Custom personalities persist
- [ ] Debate arena format works
- [ ] Can edit personalities
- [ ] Responsive on mobile/tablet

**Performance:**
- [ ] Page loads in < 3 seconds
- [ ] No lag when typing
- [ ] Animations smooth (60fps)
- [ ] No memory leaks during use

**Accessibility:**
- [ ] Screen reader announces elements correctly
- [ ] Color contrast meets WCAG AA (4.5:1)
- [ ] All images have alt text
- [ ] Form inputs have labels

---

## 🔧 Common Issues

### Backend Won't Start

**Issue:** `ModuleNotFoundError: No module named 'app'`

**Solution:**
```bash
# Make sure you're in backend directory
cd backend

# Correct command
python -m uvicorn app.main:app --reload --port 8000

# NOT: python -m uvicorn main:app
```

---

### Frontend Won't Start

**Issue:** `Cannot find module` errors

**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

---

### Voice Recording Not Working

**Issue:** No transcription appears

**Solutions:**
1. Check microphone permissions in browser
2. Try different browser (Chrome recommended)
3. Check backend logs for ASR errors
4. Verify microphone works in other apps

---

### Upload Fails

**Issue:** "File too large" or "Invalid file type"

**Solutions:**
- File must be < 10MB
- Must be audio format (MP3, WAV, OGG, WebM, M4A, FLAC)
- Try converting file to MP3
- Compress large files

---

### WebSocket Connection Failed

**Issue:** "WebSocket connection failed"

**Solutions:**
1. Verify backend is running on port 8000
2. Check browser console (F12) for errors
3. Try `http://localhost:3000` instead of `127.0.0.1`
4. Restart both frontend and backend

---

### Mock AI Not Responding

**Issue:** No response from AI

**Solution:**
This is expected behavior with mock AI:
- Mock AI uses pattern matching
- Responses are generic
- To get intelligent responses, add OpenAI/Anthropic API key
- See main README.md for setup instructions

---

## 📊 Test Results Format

**When reporting bugs, include:**

1. **What you did:** Step-by-step actions
2. **What happened:** Actual result
3. **What you expected:** Expected result
4. **Environment:**
   - OS: Windows/Linux/Mac
   - Browser: Chrome/Firefox/Safari + version
   - Backend mode: Mock/OpenAI/Anthropic
5. **Console errors:** F12 → Console tab
6. **Backend logs:** Terminal output

**Example:**
```
Bug: Voice preview doesn't play

Steps:
1. Uploaded voice sample "test.mp3"
2. Clicked play button
3. Nothing happened

Expected: Audio should play

Environment:
- Windows 11
- Chrome 120
- Mock AI mode

Console error:
Failed to load resource: net::ERR_CONNECTION_REFUSED
```

---

## 🎯 Test Coverage Goals

**Current:**
- Backend API: 13 tests ✅
- Frontend Components: 14 tests ✅
- Manual testing: Fully documented ✅

**Future Goals:**
- Backend coverage: 70%+
- Frontend coverage: 70%+
- E2E tests: Critical paths
- Integration tests: API + WebSocket

---

## 📚 Additional Resources

- **Backend Testing:** [pytest documentation](https://docs.pytest.org/)
- **Frontend Testing:** [Vitest documentation](https://vitest.dev/)
- **React Testing:** [Testing Library](https://testing-library.com/)

---

**Happy Testing! 🧪**

Found a bug? Open an issue on GitHub!
