# MDrop API notes

Base path: `/api`. Full contract and rationale live in
[`../ARCHITECTURE.md`](../ARCHITECTURE.md#34-api-surface).

| Method | Path                              | Status      |
|--------|-----------------------------------|-------------|
| GET    | `/api/health`                     | implemented |
| POST   | `/api/documents`                  | stub (501)  |
| POST   | `/api/documents/{id}/process`     | stub (501)  |
| GET    | `/api/documents/{id}/events`      | not yet added |
| GET    | `/api/documents/{id}/result`      | implemented (404 until a job exists) |
| GET    | `/api/tokenizers`                 | implemented |

Errors are JSON: `{"code": "...", "message": "..."}`, mapped from typed
exceptions in `app/core/errors.py`.

Interactive docs once the server is running: `http://localhost:8000/docs`.
