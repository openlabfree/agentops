# Sweet Flower Shop API

FastAPI backend for Our Blooms®. Spec sources: `specs/api/openapi.yaml`, `specs/database/schema.sql`.

## Setup

```bash
cd apps/backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

## Database

Start PostgreSQL (optional, for local dev):

```bash
docker compose up -d
```

Initialize from the canonical schema (includes seed data):

```bash
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sweet_flower
python scripts/init_database.py
```

## Run API

```bash
uvicorn app.main:app --reload --port 8000
```

API base: `http://localhost:8000/api/v1`

## Tests

```bash
pytest
```

Integration tests require `DATABASE_URL` pointing to an initialized database.

## Deploy (Railway)

Service name: **`flower-api`** (per workshop Sweet MCP).

### Prerequisites

1. Create a Railway project with a PostgreSQL database and a service named `flower-api`.
2. Set service variables:
   - `DATABASE_URL` — from Railway PostgreSQL
   - `CORS_ORIGINS` — production frontend URL (e.g. `https://project-gkyja.vercel.app`)
3. Add a valid **account token** to `sweet-mcp/.env`:
   - Railway → Account Settings → Tokens → Create token
   - `RAILWAY_TOKEN=<token>`

### Redeploy via Sweet MCP

In Cursor Agent chat:

> Redeploy the backend service `flower-api` on Railway.

Or call the `deploy_backend` MCP tool with `{ "service": "flower-api" }`.

### First deploy via Railway CLI

From `apps/backend` (after token is valid):

```bash
export RAILWAY_TOKEN=<your-token>
npx @railway/cli@latest link
npx @railway/cli@latest up --service flower-api
```

`Dockerfile` and `railway.toml` are included for container builds. Health check: `GET /api/v1/health`.

After the database is provisioned, run migrations once:

```bash
export DATABASE_URL=<railway-postgres-url>
python scripts/init_database.py
```
