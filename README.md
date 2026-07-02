# MDrop

Privacy-first document optimization for AI workflows. Convert heavy documents
(PDF, DOCX, XLSX, PPTX, HTML) into token-efficient Markdown, locally.

See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the full engineering contract.

## Monorepo layout

```
apps/
├── web/   # Next.js frontend
└── api/   # FastAPI backend
docs/      # architecture + API notes
```

## Environment variables

Each app has a `.env.example` — copy it to `.env` and adjust:

```bash
cp apps/web/.env.example apps/web/.env
cp apps/api/.env.example apps/api/.env
```

| App | Variable | Purpose |
|-----|----------|---------|
| web | `NEXT_PUBLIC_API_BASE_URL` | Base URL (incl. `/api`) the frontend calls. Must point at wherever the backend is actually running. |
| api | `MDROP_CORS_ORIGINS` | JSON array of frontend origins allowed to call the API. **Must include every frontend URL testers will use** (see [CORS](#cors) below). |
| api | `MDROP_APP_NAME`, `MDROP_DEBUG`, `MDROP_MAX_UPLOAD_SIZE_BYTES` | Optional — see `apps/api/.env.example` for defaults. |

`.env` files are gitignored; `.env.example` files are tracked.

## Local development

**Backend** (`apps/api`):

```bash
cd apps/api
python -m venv .venv
.venv/Scripts/activate   # Windows; use `source .venv/bin/activate` on macOS/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API runs on `http://localhost:8000`, interactive docs at `/docs`.

**Frontend** (`apps/web`):

```bash
cd apps/web
npm install
npm run dev
```

Web runs on `http://localhost:3000`.

## Production build

**Backend** — no separate build step; run without `--reload` and bind to all
interfaces (most PaaS providers set `$PORT` for you):

```bash
cd apps/api
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

A `Dockerfile` is included (`apps/api/Dockerfile`) for container-based hosts.

**Frontend**:

```bash
cd apps/web
npm install
npm run build
npm run start   # serves the production build on port 3000
```

Both were verified locally: `next build` completes cleanly (all routes
prerender as static content), and the backend test suite (`pytest`, 21 tests)
passes with `uvicorn app.main:app` serving real requests.

## CORS

The API only accepts browser requests from origins listed in
`MDROP_CORS_ORIGINS`. The default (`["http://localhost:3000"]`) only works for
local development. Before sharing a deployed link with testers, set this to
include the actual frontend URL(s), e.g.:

```
MDROP_CORS_ORIGINS=["https://mdrop.vercel.app","https://mdrop-git-preview-yourteam.vercel.app"]
```

Vercel gives every deployment a unique preview URL — include each one you plan
to share, or use your stable production domain once you promote a deployment.

## Deploying for external testers

Recommended: **Vercel** (frontend) + **Railway** (backend). Both have free
tiers and take the existing repo structure (`apps/web`, `apps/api`) without
any code changes.

1. **Backend on Railway**
   - New Project → Deploy from GitHub repo → set the service root directory to
     `apps/api`.
   - Railway auto-detects the `Dockerfile`, or you can set a custom start
     command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
   - Add the environment variables from `apps/api/.env.example` under the
     service's "Variables" tab (at minimum `MDROP_CORS_ORIGINS`, once you know
     your Vercel URL).
   - Note the generated public URL, e.g. `https://mdrop-api.up.railway.app`.

2. **Frontend on Vercel**
   - Import the repo → set the project root directory to `apps/web`.
   - Add environment variable `NEXT_PUBLIC_API_BASE_URL` =
     `https://mdrop-api.up.railway.app/api` (your Railway URL + `/api`).
   - Deploy. Vercel runs `npm install && npm run build` automatically.

3. **Close the loop**
   - Copy the Vercel deployment URL, add it to `MDROP_CORS_ORIGINS` on
     Railway, and redeploy the backend so CORS allows it.

**Alternatives:** Render or Fly.io work equally well for the backend (same
Dockerfile/start command); Netlify or Cloudflare Pages work for the frontend
if you prefer over Vercel. The only hard requirement is that
`NEXT_PUBLIC_API_BASE_URL` (frontend) and `MDROP_CORS_ORIGINS` (backend) point
at each other's real deployed URLs.

## Launch checklist

Before sending the link to testers:

- [ ] **Build** — `npm run build` (web) and `pytest` (api) both pass locally.
- [ ] **Env vars** — `NEXT_PUBLIC_API_BASE_URL` set on the frontend host;
      `MDROP_CORS_ORIGINS` set on the backend host and includes the frontend's
      real URL.
- [ ] **Backend running** — `GET https://<api-url>/api/health` returns
      `{"status":"ok"}`.
- [ ] **Frontend running** — the deployed URL loads the MDrop home page with
      no console errors.
- [ ] **Test upload** — drag a `.txt`/`.md`/`.pdf`/`.docx` file onto the
      dropzone and confirm it navigates to the results page with real metrics.
- [ ] **Test markdown download** — "Download .md" (and "Download .txt") save
      a file named `<original-name>.md` / `.txt` with the optimized content.
- [ ] **Test copy button** — "Copy Markdown" shows "Copied!" and the clipboard
      contains the markdown (paste somewhere to confirm).
