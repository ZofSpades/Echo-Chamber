# 🔧 Backend Troubleshooting Guide

## ❗ Common Backend Errors & Fixes

---

## Error 1: "ModuleNotFoundError: No module named 'main'"

**Symptom:**
```
ModuleNotFoundError: No module named 'main'
```

**Cause:** Wrong import path - main.py is in `backend/app/` not `backend/`

**Fix:**
Use the correct command:
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

**NOT:**
```bash
python -m uvicorn main:app --reload --port 8000  # ❌ Wrong
```

---

## Error 2: "Address already in use"

**Symptom:**
```
ERROR: [Errno 98] Address already in use
```

**Cause:** Port 8000 is already being used

**Fix Option 1 - Find and kill the process:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill it (replace PID with actual process ID)
kill -9 PID
```

**Fix Option 2 - Use a different port:**
```bash
python -m uvicorn app.main:app --reload --port 8001
```

Then update frontend vite.config.ts:
```typescript
proxy: {
  '/api': {
    target: 'http://localhost:8001',  // Changed port
    changeOrigin: true,
  },
}
```

---

## Error 3: "No module named 'fastapi'"

**Symptom:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Cause:** Virtual environment not activated or dependencies not installed

**Fix:**
```bash
cd /mnt/d/tts/backend
source venv/bin/activate  # Must see (venv) in prompt
pip install -r requirements.txt
```

---

## Error 4: "No such file or directory: 'venv'"

**Symptom:**
```
bash: venv/bin/activate: No such file or directory
```

**Cause:** Virtual environment doesn't exist

**Fix:**
```bash
cd /mnt/d/tts/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Error 5: Database/SQLite errors

**Symptom:**
```
sqlite3.OperationalError: no such table: ...
```

**Cause:** Database not initialized

**Fix:**
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
python -c "from app.database import init_db; init_db()"
```

Or just delete the database file and restart:
```bash
rm echo_chamber.db
# Restart server - it will recreate the database
```

---

## Error 6: "Cannot import name ..."

**Symptom:**
```
ImportError: cannot import name 'XXX' from 'app.YYY'
```

**Cause:** Missing or outdated dependencies

**Fix:**
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

---

## 🚀 Correct Startup Commands

### Standard Startup (From backend directory)
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

### From WSL Home
```bash
cd /mnt/d/tts/backend && source venv/bin/activate && python -m uvicorn app.main:app --reload --port 8000
```

### From PowerShell (Windows)
```powershell
wsl -e bash -c "cd /mnt/d/tts/backend && source venv/bin/activate && python -m uvicorn app.main:app --reload --port 8000"
```

---

## ✅ Verify Backend is Working

### Check 1: Can import main module
```bash
cd /mnt/d/tts/backend
source venv/bin/activate
python -c "from app.main import app; print('✅ Imports OK')"
```

**Expected:** ✅ Imports OK

### Check 2: Server responds
```bash
# In another terminal:
curl http://localhost:8000/docs
```

**Expected:** HTML response with API documentation

### Check 3: Health check endpoint
```bash
curl http://localhost:8000/
```

**Expected:** Some JSON response or status

---

## 📋 Quick Diagnostic Checklist

Run these commands to diagnose:

```bash
# 1. Check if in WSL
uname -a
# Should show: Linux ... Ubuntu

# 2. Check Python version
python --version
# Should be: Python 3.11+ 

# 3. Check if venv exists
ls -la /mnt/d/tts/backend/venv
# Should show: bin/ lib/ etc.

# 4. Check if venv activated
echo $VIRTUAL_ENV
# Should show: /mnt/d/tts/backend/venv

# 5. Check if FastAPI installed
pip show fastapi
# Should show: Name: fastapi, Version: ...

# 6. Check if main.py exists
ls -la /mnt/d/tts/backend/app/main.py
# Should show: main.py file

# 7. Check port 8000 available
lsof -i :8000
# Should show: nothing (port free) or existing process
```

---

## 🔍 Common Mistakes

### ❌ Wrong: Running from wrong directory
```bash
cd /mnt/d/tts
python -m uvicorn app.main:app --port 8000  # Won't work!
```

### ✅ Right: Run from backend directory
```bash
cd /mnt/d/tts/backend
python -m uvicorn app.main:app --port 8000
```

---

### ❌ Wrong: Forgetting to activate venv
```bash
cd /mnt/d/tts/backend
python -m uvicorn app.main:app --port 8000  # Uses system Python!
```

### ✅ Right: Always activate venv first
```bash
cd /mnt/d/tts/backend
source venv/bin/activate  # See (venv) in prompt
python -m uvicorn app.main:app --port 8000
```

---

### ❌ Wrong: Using Windows path in WSL
```bash
cd D:\tts\backend  # Windows path won't work in WSL!
```

### ✅ Right: Use WSL mount path
```bash
cd /mnt/d/tts/backend  # WSL path
```

---

## 🆘 Still Not Working?

### Step 1: Complete Fresh Start
```bash
# Stop all running servers
pkill -f uvicorn

# Navigate to backend
cd /mnt/d/tts/backend

# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate

# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Delete old database (if exists)
rm -f echo_chamber.db

# Start server
python -m uvicorn app.main:app --reload --port 8000
```

### Step 2: Check the actual error message
```bash
# Run without --reload to see full error
python -m uvicorn app.main:app --port 8000
```

Copy the error message and:
1. Check the specific error section above
2. Google the exact error message
3. Check if it's a dependency issue

### Step 3: Verify requirements installed
```bash
source venv/bin/activate
pip list | grep -E "fastapi|uvicorn|sqlalchemy|pydantic"
```

**Should show:**
```
fastapi        0.104.1
uvicorn        0.24.0
sqlalchemy     2.0.23
pydantic       2.5.0
```

---

## 📞 Get More Help

If still stuck, provide:
1. **Exact error message** (full traceback)
2. **Command you ran**
3. **Output of diagnostic checklist** (above)
4. **Python version** (`python --version`)
5. **OS info** (`uname -a`)

---

## ✅ Success Indicators

Backend is working when you see:

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

Then open: http://localhost:8000/docs

You should see: **FastAPI Swagger UI** with all API endpoints listed

---

**Most Common Fix:** Use `app.main:app` instead of `main:app` ✅
