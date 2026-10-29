# Local setup

## Requirements

- Python 3.11 or later
- Node.js 18 or later
- npm
- Git

Some speech and voice features download or load large dependencies. Start with the standard dependencies and enable optional integrations only when needed.

## Backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1
```

Install dependencies and run the API:

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs to check that FastAPI has started.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Vite forwards local API and WebSocket requests to port 8000.

## Configuration

Create `backend/.env` only when you need to override values from `backend/config.py`.

```env
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
USE_GPU=false
WHISPER_MODEL_SIZE=base
```

Do not commit this file. Check `backend/config.py` for the available setting names and defaults.

## Common problems

- **Port already in use:** stop the process using port 3000 or 8000, or change the relevant command/configuration.
- **Frontend cannot reach the API:** start the backend first and confirm the Vite proxy targets port 8000.
- **Model or package installation fails:** use a supported Python version and follow the dependency's platform-specific installation guidance.
- **Recording does not work:** grant the browser microphone permission and use a secure context when testing outside localhost.
