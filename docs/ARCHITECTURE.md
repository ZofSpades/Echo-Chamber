# Architecture

Echo Chamber has a React client and a FastAPI server. During development, Vite serves the frontend on port 3000 and proxies `/api` and `/ws` traffic to FastAPI on port 8000.

```text
Browser (React/Vite)
        |
        | HTTP and WebSocket
        v
FastAPI application
  | conversations and personalities
  | voice uploads and analysis
  | debates and WebSocket endpoints
  v
SQLite/data files, model-backed services, and optional provider APIs
```

## Frontend

The frontend lives in `frontend/src`.

- `App.tsx` loads personalities and starts conversations.
- `components/` contains chat, voice-library, debate, selector, loading, and error UI.
- `hooks/useAudioRecorder.ts` manages browser recording.
- `vite.config.ts` defines the development server and backend proxy.

The client calls relative `/api` URLs so that the Vite proxy handles local development routing.

## Backend

The FastAPI application is created in `backend/app/main.py`. It mounts routes for conversations, voices, debates, personalities, and WebSocket traffic. Its route modules are under `backend/app/api`.

Core services in `backend/app/core` cover language-model responses, speech recognition, speech generation, emotion detection, audio processing, and debate orchestration. These services may load models lazily; startup time and resource use depend on the selected models.

`backend/config.py` defines application settings. It reads values from environment variables and an optional `.env` file. The default development configuration uses SQLite and allows the local frontend origin.

## Data and persistence

SQLAlchemy models in `backend/app/models` represent conversations, messages, users, and voices. Runtime paths for audio, models, and data are configured in `backend/config.py`. Treat files under `data/` as local runtime state unless you intentionally choose to version them.

## API conventions

Most REST endpoints are mounted below `/api/v1`; FastAPI exposes the generated schema and interactive documentation at `/docs` while the server is running. Refer to that schema rather than duplicating endpoint payloads in this document.

## Boundaries

Provider APIs, local models, audio devices, and browser permissions are external dependencies. Code should handle missing credentials, unavailable models, and microphone denial without assuming those capabilities are present.
