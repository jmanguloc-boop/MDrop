# MDrop — Architecture Blueprint

> Privacy-first document optimization for AI workflows.
> Convert heavy documents into token-efficient Markdown, locally.

This document is the engineering contract for the MVP. It defines the repository
layout, the core domain model, the processing pipeline, the API surface, and the
frontend architecture. Implementation proceeds in the order defined in
[Build Order](#build-order).

---

## 1. Guiding principles

1. **One normalized document model.** Every input format is parsed into a single
   in-memory representation (`IntermediateDocument`). Optimization and Markdown
   rendering only ever operate on that model — never on raw PDF/DOCX/etc. This is
   the single most important decision: it decouples *parsing* from *optimizing*
   from *rendering*, so adding a format or an optimization stage is additive, not
   invasive.

2. **The core is a library, the API is a thin shell.** All logic lives in
   `services/`. FastAPI routes do validation + orchestration only. This keeps the
   door open to (a) a CLI, (b) a hosted B2B `/optimize` API, (c) a Tauri desktop
   bundle — all reusing the same core untouched.

3. **Local-first.** Files are processed in-process and never persisted beyond a
   short-lived working directory. History lives in the browser (localStorage).

4. **Typed everywhere.** Pydantic v2 on the backend, strict TypeScript on the
   frontend, with DTO shapes mirrored on both sides.

5. **Deterministic core, optional lossy layer.** Safe/Balanced modes are fully
   deterministic and reversible-in-spirit (lossless). Only Aggressive touches
   semantics, and only behind an explicit flag.

---

## 2. Monorepo layout

```
mdrop/
├── apps/
│   ├── web/                     # Next.js 15 frontend
│   └── api/                     # FastAPI backend (the core lives here)
├── docs/
│   ├── ARCHITECTURE.md          # this file
│   └── api.md                   # OpenAPI notes / examples
├── .github/workflows/ci.yml     # lint + typecheck + tests, both apps
├── docker-compose.yml           # web + api for local one-command run
├── .editorconfig
├── .gitignore
├── LICENSE                      # MIT (open source)
└── README.md
```

Kept as two independent apps rather than a heavyweight Turborepo — the shared
surface is just DTO types, which we mirror manually (small, explicit, and avoids
coupling a Python and a TS build graph for an MVP).

---

## 3. Backend architecture (`apps/api`)

```
apps/api/
├── app/
│   ├── main.py                  # app factory, CORS, error handlers, router mount
│   ├── config.py                # pydantic-settings (env, limits, price tables)
│   │
│   ├── api/
│   │   ├── deps.py              # shared dependencies (job store, settings)
│   │   └── routes/
│   │       ├── health.py
│   │       ├── documents.py     # upload · process · events(SSE) · result
│   │       └── tokenizers.py    # list supported tokenizers
│   │
│   ├── schemas/                 # DTOs — the API contract
│   │   ├── document.py          # DocumentMeta, UploadResponse
│   │   ├── optimization.py      # ProcessRequest, Mode, Toggles
│   │   ├── progress.py          # StageEvent
│   │   └── metrics.py           # TokenMetrics, CostEstimate, ProcessResult
│   │
│   ├── domain/                  # the normalized model (format-agnostic)
│   │   └── document_model.py    # IntermediateDocument + Block types
│   │
│   ├── services/                # ALL logic lives here
│   │   ├── extraction/
│   │   │   ├── base.py          # Extractor ABC -> IntermediateDocument
│   │   │   ├── registry.py      # ext/mime -> Extractor
│   │   │   ├── pdf.py           # PyMuPDF (layout) + pdfplumber (tables)
│   │   │   ├── docx.py          # python-docx
│   │   │   ├── xlsx.py          # openpyxl
│   │   │   ├── pptx.py          # python-pptx
│   │   │   ├── html.py          # selectolax/bs4
│   │   │   └── text.py          # txt + md passthrough
│   │   │
│   │   ├── optimization/
│   │   │   ├── pipeline.py      # runs an ordered list of stages, emits events
│   │   │   ├── modes.py         # Safe/Balanced/Aggressive -> stage config
│   │   │   └── stages/
│   │   │       ├── base.py      # Stage ABC (in: doc -> out: doc)
│   │   │       ├── dedupe_running.py   # repeated headers/footers
│   │   │       ├── whitespace.py       # collapse blank runs, trim
│   │   │       ├── formatting_noise.py # drop style-only spans, decorative rules
│   │   │       ├── tables.py           # compact tables, drop empty cells/cols
│   │   │       └── semantic.py         # LOSSY: repetition + summarization
│   │   │
│   │   ├── markdown/
│   │   │   └── renderer.py      # IntermediateDocument -> Markdown string
│   │   │
│   │   ├── tokenization/
│   │   │   ├── base.py          # Tokenizer ABC: count(text) -> int
│   │   │   ├── gpt.py           # tiktoken (o200k_base)
│   │   │   ├── claude.py        # approximation table / heuristic
│   │   │   ├── gemini.py        # approximation
│   │   │   └── pricing.py       # $/1K token tables -> cost saved
│   │   │
│   │   └── jobs.py              # in-memory job store + async runner (MVP)
│   │
│   ├── core/
│   │   ├── errors.py            # typed exceptions -> HTTP mapping
│   │   └── logging.py
│   └── utils/
│       └── files.py            # size/mime detection, temp workspace
│
├── tests/
│   ├── unit/                    # per-extractor, per-stage, renderer, tokenizer
│   └── integration/             # upload->process->result golden files
├── pyproject.toml               # ruff + mypy + pytest config
├── requirements.txt
└── Dockerfile
```

### 3.1 The domain model

```python
# domain/document_model.py  (shape, not final code)

BlockType = Literal[
    "heading", "paragraph", "list", "table",
    "code", "image", "quote", "rule", "pagebreak"
]

class Block(BaseModel):
    type: BlockType
    text: str | None = None          # for text-bearing blocks
    level: int | None = None         # heading depth / list depth
    rows: list[list[str]] | None = None   # tables
    meta: dict = {}                  # source page, style hints (dropped later)

class IntermediateDocument(BaseModel):
    blocks: list[Block]
    source: DocumentMeta             # filename, format, pages, size
```

Every extractor's only job: produce a faithful `IntermediateDocument`. Every
optimization stage's only job: `IntermediateDocument -> IntermediateDocument`.
The renderer's only job: `IntermediateDocument -> str`.

### 3.2 Processing flow

```
upload ──► detect format ──► Extractor ──► IntermediateDocument (baseline)
                                                    │
                                       count baseline tokens
                                                    │
                        OptimizationPipeline(mode, toggles)
                        ├─ stage: dedupe_running   ─┐
                        ├─ stage: whitespace        │ emits StageEvent
                        ├─ stage: formatting_noise  │ (name, %, status)
                        ├─ stage: tables            │
                        └─ stage: semantic (lossy)  ─┘
                                                    │
                                          MarkdownRenderer
                                                    │
                                     count optimized tokens
                                                    │
             ProcessResult { markdown, metrics{orig, opt, %, cost_saved} }
```

**Modes** map to which stages run:

| Mode        | Stages                                              | Lossy |
|-------------|-----------------------------------------------------|-------|
| Safe        | dedupe · whitespace · formatting_noise              | no    |
| Balanced    | + tables (compaction)                               | no    |
| Aggressive  | + semantic (repetition reduction, summarization)    | yes   |

**Toggles** (`preserve_tables`, `preserve_images`, `preserve_formulas`) gate
individual stages regardless of mode.

### 3.3 Processing as a job (for the staged progress UI)

The mockups show *Extracting → Reconstructing → Optimizing → Generating Markdown*
with a live percentage. To make that progress real rather than faked, processing
runs as an in-memory async job that emits `StageEvent`s consumed over
Server-Sent Events. In-memory is deliberate for the MVP (local-first, single
user); the `jobs.py` interface is written so a Redis/queue backend can drop in
later without touching routes.

### 3.4 API surface

| Method | Path                              | Purpose                                   |
|--------|-----------------------------------|-------------------------------------------|
| GET    | `/api/health`                     | liveness                                  |
| POST   | `/api/documents`                  | multipart upload → validate → `DocumentMeta` (filename, size, pages, est tokens) |
| POST   | `/api/documents/{id}/process`     | start job with `{mode, tokenizer, toggles}` |
| GET    | `/api/documents/{id}/events`      | **SSE** stream of `StageEvent`            |
| GET    | `/api/documents/{id}/result`      | final `ProcessResult` (markdown + metrics)|
| GET    | `/api/tokenizers`                 | supported tokenizers + pricing metadata   |

---

## 4. Frontend architecture (`apps/web`)

```
apps/web/
├── src/
│   ├── app/
│   │   ├── layout.tsx           # ThemeProvider (next-themes) + AppShell
│   │   ├── page.tsx             # Home: hero + dropzone + feature cards
│   │   ├── configure/page.tsx   # optimization config (mode + toggles)
│   │   ├── process/page.tsx     # staged progress screen
│   │   ├── results/page.tsx     # metric cards + two-pane diff
│   │   ├── history/page.tsx     # local history table
│   │   ├── settings/page.tsx    # defaults, theme, tokenizer, export
│   │   └── globals.css          # tokens + light/dark CSS variables
│   │
│   ├── components/
│   │   ├── ui/                  # shadcn/ui primitives
│   │   ├── layout/
│   │   │   ├── AppShell.tsx
│   │   │   ├── Sidebar.tsx      # Inicio · Nuevo documento · Historial · Plantillas · Ajustes
│   │   │   └── PlanCard.tsx     # "Mejora tu plan" footer card
│   │   ├── brand/
│   │   │   └── Logo.tsx         # theme-aware swap (VersionD ↔ VersionN)
│   │   ├── upload/
│   │   │   ├── Dropzone.tsx
│   │   │   └── FormatBadges.tsx
│   │   ├── optimize/
│   │   │   ├── ModeSelector.tsx
│   │   │   └── ToggleRow.tsx
│   │   ├── process/
│   │   │   └── StageProgress.tsx
│   │   └── results/
│   │       ├── MetricCards.tsx
│   │       └── DiffPreview.tsx  # original ↔ optimized panes
│   │
│   ├── lib/
│   │   ├── api/
│   │   │   ├── client.ts        # fetch wrapper, base URL, errors
│   │   │   ├── documents.ts     # upload/process/result + SSE subscribe
│   │   │   └── types.ts         # DTOs mirrored from backend schemas
│   │   ├── format.ts            # humanize bytes / numbers / currency
│   │   └── constants.ts         # formats, modes, tokenizers, copy
│   │
│   ├── hooks/
│   │   ├── useUpload.ts
│   │   ├── useProcessing.ts     # subscribes to SSE, tracks stage %
│   │   └── useHistory.ts        # localStorage CRUD + search/filter/sort
│   │
│   └── store/                   # zustand (client state)
│       ├── settings.store.ts    # theme, default mode, tokenizer, toggles
│       └── session.store.ts     # current document + result in flight
│
├── public/
│   ├── logo-light.png           # VersionD.png
│   └── logo-dark.png            # VersionN.png
├── tailwind.config.ts
├── tsconfig.json                # strict: true
├── next.config.ts
└── package.json
```

### 4.1 State strategy
- **Server state** (upload, process, result): TanStack Query + a small SSE hook.
- **Client state** (settings, in-flight session): zustand, persisted to
  localStorage for settings.
- **History**: localStorage only — matches the "stays on your machine" promise.
- **Theme**: `next-themes` with `class` strategy; `Logo.tsx` reads `resolvedTheme`
  and swaps assets after mount (hydration-safe), preserving aspect ratio via a
  fixed-height container with `width: auto`.

### 4.2 Design system
- Tailwind + CSS variables for both themes. Accent blues `#2563EB / #3B82F6 /
  #60A5FA`. Light: near-white bg, white cards, soft gray borders, subtle shadow.
  Dark: deep charcoal bg, dark-gray cards, slate borders.
- Framer Motion for the dropzone hover, stage transitions, and metric count-ups.
- Target feel: macOS / Linear / Notion — restrained, high-contrast typography,
  generous spacing, one accent color, minimal shadows.

---

## 5. Cross-cutting concerns

- **Validation:** size ceiling + MIME/extension allowlist enforced server-side in
  `POST /documents`; friendly client-side pre-check mirrors it.
- **Errors:** typed backend exceptions map to consistent JSON `{code, message}`;
  the API client surfaces them as toasts.
- **Testing:** golden-file integration tests (sample doc per format → expected
  markdown + metric bounds); unit tests per stage and tokenizer.
- **Quality gates:** ruff + mypy (api), eslint + tsc --noEmit (web), pytest, run
  in CI on every PR.
- **Config:** all limits, price tables, and the CORS origin live in `config.py`
  and `.env` — no magic numbers in logic.

---

## 6. Build order

1. **Architecture** ← *this document.*
2. **Backend core**: domain model → extractors (text/md first, then pdf/docx/xlsx/pptx/html) → tokenizers → renderer → optimization pipeline + modes → routes + SSE jobs. Ships with tests and a running OpenAPI.
3. **Frontend shell**: theme system, `Logo` swap, `AppShell`/`Sidebar`, design tokens, home + dropzone.
4. **Features, one at a time**: upload+metadata → configure → processing (SSE) → results (metrics + diff) → history → settings.

Each step lands runnable and tested before the next begins.
```
