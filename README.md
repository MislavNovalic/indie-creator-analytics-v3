# Indie Creator Analytics

Open-source creator analytics platform for indie creators — momentum scoring, cross-platform resonance mapping, and Claude-powered narrative intelligence.
**Tech stack:** Vue 3 + TypeScript + FastAPI + PostgreSQL + Docker

---

## Quick Start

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

## Features

| Phase | Status | What's inside |
|-------|--------|---------------|
| Phase 1 | ✅ Complete | Auth, YouTube mock data, subscriber/views/CTR/watch time charts, video list |
| Phase 2 | ✅ Complete | Momentum Score gauge, breakout detection, content decay curves, multi-channel comparison, CSV export |
| Phase 3 | ✅ Complete | Multi-platform connect (Twitch, Substack, Spotify), cross-platform resonance map, live sparklines |
| Phase 4 | ✅ Complete | Live anomaly feed, goal tracker with AI-projected ETAs, Claude-powered weekly narrative brief, content gap radar |

### Phase 2 — Momentum Analytics
- **Momentum Score** (0–100) — proprietary composite of growth velocity, CTR performance vs. channel baseline, and watch time retention. Rendered as an animated gauge with sub-score breakdown.
- **Breakout Detection** — flags videos performing 1.8× above the channel's median daily views, classified as `viral`, `spike`, or `evergreen`.
- **Content Decay Curves** — SVG overlay showing how each video's views decay over 30 days with a log-based decay coefficient (λ). Instantly distinguishes spike content from evergreen.
- **Multi-Channel Comparison** — overlay all channels on one chart with a metric switcher (subscribers / views / watch time / CTR).
- **CSV Export** — download any channel's time-series metrics for any date range.

### Phase 3 — Cross-Platform Resonance
- Connect Twitch, Substack, and Spotify through a realistic OAuth-style flow (simulated, no real API keys needed).
- Each connected platform seeds 90 days of realistic metrics with live sparkline charts.
- **Resonance Map** — a heatmap of 5 content themes (Tutorial, Live, Long-Form, Quick Entertainment, Community) × connected platforms showing where your content resonates most. Adapts to your channel's dominant category.

### Phase 4 — Creative Intelligence
- **Live Signal Feed** — rule-based anomaly detection across views, CTR, and subscriber metrics. Flags surges, drops, and unusual patterns with severity levels.
- **Goal Tracker** — create and manage creator milestones (subscribers, views, videos published) with AI-projected completion ETAs calculated from your real growth velocity.
- **AI Narrative Brief** — Claude reads your actual metrics and writes a ~250-word analyst-style letter about your week. Falls back to a heuristic summary if no API key is configured.
- **Content Gap Radar** — Claude (or curated heuristics) identifies 5 adjacent topics your audience likely wants that you haven't covered yet, with demand estimates and reasoning.

---

## Enabling Claude AI (Phase 4)

The AI brief and content gap features work in heuristic mode by default. To enable real Claude-generated analysis, pass your API key at startup:

```bash
ANTHROPIC_API_KEY=sk-ant-api03-... docker compose up --build
```

Or add it to a `.env` file in the project root:

```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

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

---

## Project structure

```
indie-creator-analytics/
├── backend/          FastAPI + SQLAlchemy
│   └── app/
│       ├── api/      Route handlers (auth, channels, metrics, analytics, platforms, insights)
│       ├── models/   SQLAlchemy ORM models
│       ├── schemas/  Pydantic schemas
│       ├── core/     Security & deps
│       └── seed/     Mock data generator
├── frontend/         Vue 3 + Vite + TypeScript
│   └── src/
│       ├── pages/    Route-level pages
│       ├── components/
│       ├── stores/   Pinia state (auth, theme)
│       └── composables/
└── docker-compose.yml
```

---

## API reference

Full interactive docs available at `http://localhost:9000/docs` once the stack is running.

| Prefix | Description |
|--------|-------------|
| `POST /api/v1/auth/login` | Authenticate and get JWT |
| `GET /api/v1/channels` | List user's channels |
| `GET /api/v1/channels/{id}/metrics` | Time-series metrics (7–365 days) |
| `GET /api/v1/analytics/momentum/{id}` | Momentum score + breakout videos |
| `GET /api/v1/analytics/decay/{id}` | Content decay curves |
| `GET /api/v1/analytics/compare` | Multi-channel metric comparison |
| `GET /api/v1/analytics/export/{id}` | CSV export |
| `GET /api/v1/platforms` | List connected platforms |
| `POST /api/v1/platforms/{platform}/connect` | Connect a platform |
| `GET /api/v1/platforms/resonance/map` | Cross-platform resonance map |
| `GET /api/v1/insights/anomalies/{id}` | Detect metric anomalies |
| `POST /api/v1/insights/brief/{id}` | Generate AI weekly brief |
| `GET /api/v1/insights/content-gaps/{id}` | Content gap analysis |
| `GET/POST /api/v1/insights/goals` | Goal CRUD |
