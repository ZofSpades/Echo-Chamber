# Deployment notes

This repository includes a development-oriented FastAPI and Vite setup. It does not provide a complete production deployment configuration, container image, or managed infrastructure definition. Treat the steps below as planning notes, not a copy-and-paste production recipe.

## Before deploying

- Set `DEBUG=false` and replace the default `SECRET_KEY`.
- Store provider credentials outside the repository.
- Restrict `CORS_ORIGINS` to the deployed frontend origin.
- Use a persistent database and storage location if conversation or voice data must survive restarts.
- Decide whether model inference runs locally or through a provider.
- Set resource limits for model loading, audio uploads, and generated audio storage.
- Review access control before exposing conversation or voice endpoints publicly.

## Build the frontend

```bash
cd frontend
npm ci
npm run build
```

The generated files are written to `frontend/dist`. Serve them from a static web server or CDN, and route `/api` and `/ws` to the backend.

## Run the backend

Install the backend requirements in an isolated environment, provide configuration through environment variables, and run an ASGI server appropriate for the target platform. A reverse proxy should terminate TLS and enforce request-size, timeout, and rate-limit policies.

The backend currently expects local filesystem paths for several runtime directories. Confirm that those paths are writable by the application process and that generated audio is not exposed without access controls.

## Operational checks

- Confirm `/health` responds after deployment.
- Confirm the frontend can reach `/api/v1/personalities` through the proxy.
- Test a browser WebSocket connection from the deployed origin.
- Verify logs do not contain credentials or uploaded-audio paths that should remain private.
- Back up persistent data before changing database or storage configuration.

## Limitations

Model installation, GPU support, voice processing, and external LLM providers vary by operating system and environment. Validate those paths in a staging environment before making availability or performance commitments.
