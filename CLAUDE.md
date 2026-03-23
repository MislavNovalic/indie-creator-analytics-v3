# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Indie Creator Analytics v3 is a full-stack YouTube analytics dashboard. The frontend is a Vue 3 SPA; the backend is a FastAPI + PostgreSQL service. Everything runs via Docker Compose.

**Demo account:** `demo@example.com` / `demo1234`

## Commands

### Running the full stack
```bash
docker compose up --build
```
- Frontend: http://localhost:5173
- Backend API: http://localhost:9000
- API docs (Swagger): http://localhost:9000/docs

### Frontend (inside `frontend/`)
```bash
npm run dev       # Vite dev server on :5173
npm run build     # TypeScript check + production build
npm run preview   # Preview production build
```

### Backend (inside `backend/`)
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Architecture

### Frontend (`frontend/src/`)
- **`pages/`** — Route-level views (Analytics, Channel, Connect, Insights, Register, Videos)
- **`components/`** — Reusable UI components (charts, layout)
- **`stores/`** — Pinia state: `auth`, `theme`
- **`composables/useApi.ts`** — Axios wrapper for all API calls
- **`router/index.ts`** — Vue Router config
- **`types/`** — Shared TypeScript interfaces

Vite proxies `/api/*` → `http://backend:8000` in dev. Path alias `@` maps to `src/`.

### Backend (`backend/app/`)
- **`main.py`** — FastAPI app entry; seeds DB on first startup
- **`api/`** — Route handlers for `auth`, `channels`, `metrics`
- **`models/`** — SQLAlchemy ORM: `User`, `Channel`, `Video`, metrics tables
- **`schemas/`** — Pydantic request/response validation
- **`core/`** — JWT auth (`security.py`) and dependency injection (`deps.py`)
- **`seed/seeder.py`** — Mock data seeder (runs automatically on startup)
- **`database.py`** — SQLAlchemy session/engine setup
- **`config.py`** — Env-driven configuration

All routes are prefixed `/api/v1`. Health check at `/health`.

### Infrastructure (`docker-compose.yml`)
Four services: `postgres` (port 5432), `redis` (port 6379), `backend` (internal :8000 → host :9000), `frontend` (:5173). The backend reads `DATABASE_URL`, `REDIS_URL`, and `SECRET_KEY` from environment.

## Implementation Status

- **Phase 1 (complete):** Auth, YouTube mock data, subscriber/views charts, video list
- **Phases 2–4 (stubs):** Multi-platform connect (Twitch, Substack, Spotify), analytics engine, AI insight layer
