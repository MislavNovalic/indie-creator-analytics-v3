# Indie Creator Analytics

Open-source YouTube analytics dashboard for indie creators.  
**Tech stack:** Vue 3 + TypeScript + FastAPI + PostgreSQL + Docker

---

## Quick Start (WSL2 / Linux / macOS)

### Prerequisites
- Docker Desktop (with WSL2 backend enabled on Windows)
- Git

### 1. Clone & start

```bash
git clone https://github.com/your-org/indie-creator-analytics.git
cd indie-creator-analytics
docker compose up --build
```

First build takes ~3 minutes (downloading images + installing deps).

### 2. Open in browser

| Service    | URL                         |
|------------|-----------------------------|
| Frontend   | http://localhost:5173        |
| API docs   | http://localhost:9000/docs   |
| API health | http://localhost:9000/health |

### 3. Demo login

The app auto-seeds a demo account on first startup:

```
Email:    demo@example.com
Password: demo1234
```

Or click the **"Fill demo credentials"** button on the login page.

---

## What's included

| Phase | Status | Features |
|-------|--------|----------|
| Phase 1 | ✅ Working | Auth, YouTube mock data, subscriber/views charts, video list |
| Phase 2 | 🔵 Stub | Analytics engine UI (watch time, CTR, impressions) |
| Phase 3 | 🔵 Stub | Multi-platform connect (Twitch, Substack, Spotify) |
| Phase 4 | 🔵 Stub | AI intelligence layer (trend detection, best time to post) |

---

## Development

```bash
# Rebuild after code changes
docker compose up --build

# Stop everything
docker compose down

# Wipe DB and reseed fresh
docker compose down -v
docker compose up --build

# View backend logs
docker compose logs -f backend

# View frontend logs
docker compose logs -f frontend
```

## Environment variables

Copy `.env.example` to `.env` to override defaults:

```bash
cp .env.example .env
```

---

## Project structure

```
indie-creator-analytics/
├── backend/          FastAPI + SQLAlchemy
│   └── app/
│       ├── api/      Route handlers
│       ├── models/   SQLAlchemy ORM models
│       ├── schemas/  Pydantic schemas
│       ├── core/     Security & deps
│       └── seed/     Mock data generator
├── frontend/         Vue 3 + Vite + TypeScript
│   └── src/
│       ├── pages/    Route-level pages
│       ├── components/
│       ├── stores/   Pinia state
│       └── composables/
└── docker-compose.yml
```
