# Echo Chamber

Echo Chamber is a local web application for experimenting with voice-driven conversations and configurable AI personalities. It combines a React frontend with a FastAPI backend for chat, speech processing, voice samples, and debate-style prompts.

The project is a work in progress. Some features need external services or locally installed models, and their availability depends on your environment.

## Features

- Create conversations with selectable personalities
- Record audio in the browser and send it to the backend
- Store and inspect voice samples
- Run multi-personality debate prompts
- Use mock responses during local development or configure supported LLM providers
- Generate speech with the configured TTS engine

## Requirements

- Python 3.11 or later
- Node.js 18 or later
- npm
- A microphone for recording features

Optional integrations and model-backed features may need additional system dependencies, API credentials, disk space, or compatible hardware.

## Run locally

Clone the repository:

```bash
git clone https://github.com/ZofSpades/Echo-Chamber.git
cd Echo-Chamber
```

Start the backend in one terminal:

```bash
cd backend
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Start the frontend in another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The development server proxies `/api` and `/ws` requests to the backend at port 8000. The backend API documentation is available at http://localhost:8000/docs.

## Configuration

The backend reads settings from `backend/config.py` and, when present, `backend/.env`. Common values include:

```env
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
USE_GPU=false
WHISPER_MODEL_SIZE=base
```

Do not commit API keys or local environment files. Without provider credentials, the conversation service uses its configured mock provider.

## Project layout

```text
backend/       FastAPI application, API routes, models, and tests
frontend/      React and Vite application
docs/          Setup, architecture, testing, design, and deployment notes
scripts/       Local installation and diagnostic helpers
data/          Runtime data created by the application
```

## Documentation

- [Setup](docs/SETUP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Testing](docs/TESTING.md)
- [Deployment notes](docs/DEPLOYMENT.md)
- [Design notes](docs/DESIGN.md)

## Contributing

Open an issue or pull request with a focused description of the change and the validation you ran. Keep credentials, generated audio, model files, and local databases out of commits.

## License

This project is licensed under the [MIT License](LICENSE).
