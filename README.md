## Project Directory Structure
```
sweet-flower-shop/

├── AGENTS.md
│
├── product/
│   ├── vision.md
│   ├── prd.md
│   └── milestones.yaml
│
├── specs/
│   ├── architecture/
│   ├── api/
│   ├── database/
│   └── ui/
│
├── skills/
│   ├── planner/
│   ├── architect/
│   ├── figma-ui/
│   ├── backend/
│   ├── qa/
│   ├── security/
│   └── release/
│
├── .cursor/
│   ├── index.mdc
│   └── rules/
│       ├── architecture.mdc
│       ├── frontend.mdc
│       ├── backend.mdc
│       ├── testing.mdc
│       └── security.mdc
│
├── apps/
│   ├── frontend/
│   └── backend/
│
├── tests/
│
├── mcp/
│   └── auth-proxy/
│
└── plans/
```
## First Prompt for Cursor
```
Read the Sweet Flower Shop Figma.

Generate:

specs/ui/screens.md
specs/ui/components.md
specs/ui/flows.md
specs/ui/design-tokens.json

Do not generate code.

Treat Figma as the source of truth.

Follow AGENTS.md.
```

## Prompt to fetch design
```

Call get_design_context for:
https://www.figma.com/design/0iQmI2bsetLm1j78gWUBpE/Sweet-Flower-Shop_v2?node-id=4002-251

Generate specs (no code):
- specs/ui/screens.md
- specs/ui/components.md
- specs/ui/flows.md
- specs/ui/design-tokens.json

Follow AGENTS.md and skills/figma-ui/SKILL.md.
```
## Domain Model
```
Read all UI specifications.

Generate:

specs/domain/domain-model.md

Identify:

- business entities
- relationships
- validations
- business rules

Do not generate code.

```

## Database Specification
```
Read domain-model.md

Generate:

specs/database/schema.sql

PostgreSQL only.

Do not generate ORM models.
```

## API Specification
```
Read:

- screens.md
- flows.md
- domain-model.md

Generate:

specs/api/openapi.yaml

REST API.

No implementation.
```
## Architecture Specification
```
Generate architecture specification.

Technology decisions:

Frontend:
Next.js 15

Backend:
FastAPI

Database:
PostgreSQL

Storage:
Cloudinary

Deployment:
Vercel + Railway

Authentication:
Auth MCP

No code.
```
## Security Specification
```
Generate security specification.

Requirements:

- Auth MCP
- RBAC
- Input validation
- Upload validation
- Audit logging
```
## Implementation Plan
```
Read all specifications.

Generate:

plans/mvp-implementation-plan.md

Include:

- milestones
- dependencies
- tasks
- acceptance criteria

Do not generate code.
```
## Agent Assignment
```
Assign work to agents.

Planner
Architect
UI
Backend
QA
Security
Release

Generate ownership matrix.
```
# Only After All This
```
Review all specifications.

Generate implementation from specs.

Follow AGENTS.md.

Generate code incrementally.

Start with database and API.

Do not deploy.
```