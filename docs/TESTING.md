# Testing

Run validation from the component you changed. The commands below are the project-level entry points currently defined in the repository.

## Frontend

```bash
cd frontend
npm install
npm run test:run
npm run build
```

Use `npm run test` for watch mode. A successful production build is useful after TypeScript or styling changes.

## Backend

```bash
cd backend
python -m pytest
```

The backend test suite and API behavior may depend on installed optional packages and local runtime paths. Report those prerequisites when adding a test.

## Manual smoke test

With the backend on port 8000 and the frontend on port 3000:

1. Open the frontend and confirm that personalities load.
2. Start a conversation and send a text message.
3. Open the voice library and confirm that its empty and upload states render.
4. Open the debate view and confirm validation rejects an insufficient number of participants.
5. Visit http://localhost:8000/health and http://localhost:8000/docs.

For recording tests, use a browser with microphone permission. Do not use another person's voice sample without their permission.

## Before opening a pull request

- Run the relevant automated tests.
- Run the frontend build for frontend changes.
- Check browser console and backend logs for new errors.
- Describe any skipped validation and the reason.
