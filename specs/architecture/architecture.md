# Architecture Specification — Sweet Flower Shop (Our Blooms®)

**Version:** 1.0  
**Status:** Approved for implementation planning  
**Methodology:** Spec Driven Development (`AGENTS.md`)

---

## 1. Purpose

This document defines the system architecture for **Our Blooms®**, a marketing and catalog web application. It records technology decisions, structural boundaries, deployment topology, and integration patterns.

Implementation must conform to this specification and the derived specs listed in §2. **Architecture changes require a spec update before code changes.**

---

## 2. Specification hierarchy

| Layer | Source of truth | Path |
|-------|-----------------|------|
| Product vision | Product docs | `product/` |
| UI / UX | Figma + UI specs | Figma MCP, `specs/ui/` |
| Domain | Domain model | `specs/domain/domain-model.md` |
| Database | PostgreSQL schema | `specs/database/schema.sql` |
| API | OpenAPI | `specs/api/openapi.yaml` |
| Architecture | This document | `specs/architecture/architecture.md` |
| Agent rules | Cursor rules | `.cursor/rules/` |

Code in `apps/` is a **generated artifact**, not a source of truth.

---

## 3. System overview

Our Blooms® is a **read-heavy marketing site** with three public routes (`/`, `/about`, `/gallery`), a browsable seasonal product catalog (display-only), and admin content management (authenticated). There is no e-commerce, checkout, or end-user authentication in the current scope.

```mermaid
flowchart TB
  subgraph clients [Clients]
    Browser[Web Browser]
    Admin[Admin / Agent Tools]
  end

  subgraph vercel [Vercel]
    Next[Next.js 15 Frontend]
  end

  subgraph railway [Railway]
    API[FastAPI Backend]
    PG[(PostgreSQL)]
  end

  subgraph external [External Services]
    Cloudinary[Cloudinary CDN]
    AuthMCP[Auth MCP]
  end

  Browser --> Next
  Admin --> API
  Next -->|REST /api/v1| API
  API --> PG
  API --> Cloudinary
  API --> AuthMCP
  Next -->|Image URLs| Cloudinary
```

### 3.1 Quality attributes

| Attribute | Target |
|-----------|--------|
| Availability | Public pages served reliably via Vercel CDN |
| Performance | Server-rendered pages; API responses cacheable where safe |
| Security | No secrets in repo; admin routes authenticated via Auth MCP |
| Maintainability | Spec-first; layered backend; component-driven frontend |
| Accessibility | Alt text on media; semantic HTML per UI specs |

---

## 4. Technology decisions

### 4.1 Stack summary

| Concern | Technology | Version / notes |
|---------|------------|-----------------|
| **Frontend** | Next.js | 15, App Router |
| **Frontend language** | TypeScript | Strict mode |
| **Frontend styling** | Tailwind CSS | Design tokens from `specs/ui/design-tokens.json` |
| **UI components** | shadcn/ui | Per `frontend.mdc` |
| **Backend** | FastAPI | Python 3.11+ |
| **ORM** | SQLAlchemy | Maps to `schema.sql`; migrations required |
| **Database** | PostgreSQL | 15+ on Railway |
| **Media storage** | Cloudinary | Uploads and optimized delivery URLs |
| **Frontend hosting** | Vercel | Production + preview deployments |
| **Backend hosting** | Railway | API + PostgreSQL |
| **Authentication** | Auth MCP | Admin only; no public user auth |

### 4.2 Rationale

**Next.js 15 (App Router)** — Server Components for SEO and fast initial paint on marketing pages; file-based routing maps cleanly to `/`, `/about`, `/gallery`. Supports loading/error UI states required by `screens.md`.

**FastAPI** — Typed request/response models align with OpenAPI as contract; async support; clear layering for service and repository patterns per `backend.mdc`.

**PostgreSQL** — Relational model matches domain entities (products, services, content sections, navigation). Constraints in `schema.sql` enforce business rules at persistence layer.

**Cloudinary** — Centralized image pipeline; avoids storing binary assets in PostgreSQL; supports responsive transforms. Figma MCP asset URLs must not reach production (domain rule).

**Vercel + Railway** — Frontend and API deploy independently; Vercel edge for static/SSR assets; Railway for stateful API and database co-location.

**Auth MCP** — Single authentication integration point per `architecture.mdc` and `security.mdc`. Public site remains unauthenticated; admin CRUD endpoints require bearer token validation.

---

## 5. Application architecture

### 5.1 Repository layout

```
apps/
├── frontend/          # Next.js 15 application
└── backend/           # FastAPI application

tests/                 # Cross-cutting integration / E2E
mcp/
└── auth-proxy/        # Auth MCP integration boundary
plans/                 # Implementation plans (generated)
specs/                 # All specifications (source of truth)
```

### 5.2 Frontend architecture (Next.js 15)

```mermaid
flowchart TB
  subgraph next [apps/frontend]
    Routes[App Router pages]
    Layout[Root layout — Nav + Footer]
    Components[UI components]
    Lib[API client + tokens]
    Tokens[design-tokens.json]
  end

  Routes --> Layout
  Routes --> Components
  Components --> Lib
  Components --> Tokens
  Lib -->|HTTPS| API[FastAPI /api/v1]
```

| Layer | Responsibility |
|-------|----------------|
| **App Router** | Route segments: `/`, `/about`, `/gallery` |
| **Layouts** | Shared chrome — `Nav`, `Footer` from `GET /site-layout` |
| **Pages** | Fetch aggregated page payloads (`/home`, `/about`, `/gallery`) |
| **Components** | Map to `specs/ui/components.md`; shadcn/ui primitives |
| **API client** | Typed fetch from OpenAPI schemas; error/loading states |
| **Design tokens** | CSS variables derived from `design-tokens.json`; no hardcoded colors |

**Rendering strategy:**

| Page | Strategy | API endpoint |
|------|----------|--------------|
| Home | SSR or SSG with revalidation | `GET /api/v1/home` |
| About | SSR or SSG with revalidation | `GET /api/v1/about` |
| Gallery | SSR with client retry on error | `GET /api/v1/gallery` |

**Responsive behavior:** Desktop (≥1280), Tablet (800), Mobile (375) per Figma frames. Mobile uses hamburger nav (`Nav Mobile` component).

**Forbidden:** Inline styles, hardcoded spacing/colors (`frontend.mdc`).

### 5.3 Backend architecture (FastAPI)

```mermaid
flowchart TB
  subgraph api [apps/backend]
    Router[API routers — OpenAPI paths]
    Service[Service layer]
    Repo[Repository layer]
    Models[SQLAlchemy models]
    Schemas[Pydantic schemas]
  end

  Router --> Service
  Service --> Repo
  Repo --> Models
  Router --> Schemas
  Models --> PG[(PostgreSQL)]
```

| Layer | Responsibility |
|-------|----------------|
| **Routers** | HTTP mapping per `openapi.yaml`; input validation |
| **Schemas** | Pydantic models matching OpenAPI components |
| **Service** | Business rules (BR-xxx from domain model); orchestration |
| **Repository** | CRUD; queries; transaction boundaries |
| **Models** | SQLAlchemy ORM reflecting `schema.sql` |

**Endpoint groups:**

| Tag | Auth | Purpose |
|-----|------|---------|
| Health, Site, Pages, Catalog, Services, Content | Public | Frontend consumption |
| Admin | Bearer (Auth MCP) | Content CRUD |

**Requirements** (`backend.mdc`): typed responses, service layer, repository layer, validation, migrations, tests.

### 5.4 Data architecture

PostgreSQL schema defined in `specs/database/schema.sql`. Key entity groups:

| Group | Tables | Domain entities |
|-------|--------|-----------------|
| Site | `pages`, `navigation_*`, `call_to_actions`, `content_sections` | Page, NavigationItem, ContentSection |
| Business | `businesses`, `brand_*`, `contact_channels` | Business, BrandStory |
| Catalog | `product_categories`, `products` | Product, ProductCategory |
| Services | `services`, `service_presentations` | Service |
| Media | `media_assets` | MediaAsset |
| Marketing | `promotions` | Promotion |

**Migrations:** Alembic (or equivalent) generated from schema evolution; never modify production schema without spec update.

**Seed data:** Initial content from `schema.sql` seed section; production media URLs replaced with Cloudinary URLs.

---

## 6. Integration architecture

### 6.1 Frontend ↔ API

| Concern | Decision |
|---------|----------|
| Protocol | HTTPS REST JSON |
| Base path | `/api/v1` |
| Contract | `specs/api/openapi.yaml` |
| Client generation | Optional OpenAPI codegen for TypeScript types |
| Errors | Standard `Error` schema; frontend shows retry banner per `screens.md` |
| CORS | Backend allows Vercel frontend origin only |

**Primary data flows:**

```mermaid
sequenceDiagram
  participant U as User
  participant N as Next.js
  participant A as FastAPI
  participant D as PostgreSQL

  U->>N: Visit /gallery
  N->>A: GET /api/v1/site-layout
  A->>D: Query nav, footer, business
  D-->>A: Rows
  A-->>N: SiteLayout JSON
  N->>A: GET /api/v1/gallery
  A->>D: Query page, products, services
  D-->>A: Rows
  A-->>N: GalleryPagePayload JSON
  N-->>U: Rendered page
```

### 6.2 Cloudinary

| Concern | Decision |
|---------|----------|
| Usage | Product images, hero assets, carousel, footer backgrounds |
| Upload path | Admin uploads via API → Cloudinary → `media_assets.url` stored in PostgreSQL |
| Delivery | Frontend renders `MediaAsset.url` from API responses |
| Validation | MIME type, size limits, alt text required (domain + security rules) |
| Prohibited | Figma MCP temporary URLs in production |

Environment variables (names only — values never in repo):

- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

### 6.3 Auth MCP

| Concern | Decision |
|---------|----------|
| Scope | Admin API routes only (`/admin/*`) |
| Public routes | No authentication |
| Integration | `mcp/auth-proxy/` validates bearer tokens |
| Mechanism | JWT bearer per OpenAPI `bearerAuth` security scheme |
| Rules | No auth bypass; least privilege (`security.mdc`) |

Auth MCP is the **only** authentication provider. Do not add alternate auth libraries without architecture spec update.

---

## 7. Deployment architecture

```mermaid
flowchart LR
  subgraph prod [Production]
    Users[Users]
    Vercel[Vercel — Next.js]
    RailwayAPI[Railway — FastAPI]
    RailwayDB[Railway — PostgreSQL]
    CDN[Cloudinary CDN]
  end

  Users --> Vercel
  Vercel --> RailwayAPI
  RailwayAPI --> RailwayDB
  Vercel --> CDN
  RailwayAPI --> CDN
```

| Component | Platform | Responsibility |
|-----------|----------|----------------|
| Frontend | **Vercel** | Build, SSR/SSG, CDN, preview deployments per PR |
| API | **Railway** | FastAPI container, auto-restart, health checks |
| Database | **Railway** | Managed PostgreSQL, backups, connection pooling |
| Media | **Cloudinary** | Asset storage and transformation |

### 7.1 Environments

| Environment | Frontend | API | Database |
|-------------|----------|-----|----------|
| Local | `localhost:3000` | `localhost:8000` | Local PostgreSQL or Railway dev |
| Preview | Vercel preview URL | Railway staging (optional) | Staging DB |
| Production | Production domain | Railway production | Railway production DB |

### 7.2 Configuration

All secrets and environment-specific values via **environment variables**. No credentials in repository, specs, or client bundles (`architecture.mdc`, `security.mdc`).

| Variable (example) | Component | Purpose |
|--------------------|-----------|---------|
| `DATABASE_URL` | Backend | PostgreSQL connection |
| `API_BASE_URL` | Frontend | FastAPI base URL |
| `CLOUDINARY_*` | Backend | Media upload |
| `AUTH_MCP_*` | Backend / auth-proxy | Token validation |
| `CORS_ORIGINS` | Backend | Allowed frontend origins |

### 7.3 CI/CD (target state)

| Stage | Action |
|-------|--------|
| PR | Lint, typecheck, unit tests, OpenAPI/schema drift check |
| Merge to main | Deploy frontend to Vercel; deploy API to Railway |
| Database | Migrations run before API rollout |

---

## 8. Security architecture

| Control | Implementation |
|---------|----------------|
| Secrets management | Environment variables only |
| Input validation | Pydantic (API) + PostgreSQL constraints |
| Upload validation | Cloudinary + API MIME/size checks |
| Authentication | Auth MCP for `/admin/*` |
| Authorization | RBAC via Auth MCP (detailed in security spec) |
| HTTPS | Enforced on Vercel and Railway |
| CORS | Restricted to known frontend origins |
| Audit | Admin mutations logged (security spec) |

Public catalog and page endpoints are intentionally unauthenticated. Rate limiting on API is recommended for production but not yet specified.

---

## 9. Cross-cutting concerns

### 9.1 Error handling

| Layer | Behavior |
|-------|----------|
| API | Structured `Error` JSON; appropriate HTTP status codes |
| Frontend | Error banners with retry (Gallery, About loading states per `screens.md`) |
| Gallery empty | `products: []` → "No arrangements available" (BR-026) |

### 9.2 Caching

| Resource | Strategy |
|----------|----------|
| Page payloads | `Cache-Control` with short TTL + stale-while-revalidate |
| Site layout | Shared cache across pages |
| Media | Long-lived Cloudinary CDN cache |
| Admin mutations | Cache invalidation or short TTL |

### 9.3 Observability (target state)

| Signal | Tool (TBD at implementation) |
|--------|-------------------------------|
| API logs | Railway logging |
| Frontend errors | Vercel analytics / error tracking |
| Health | `GET /api/v1/health` for Railway health checks |

---

## 10. Scope boundaries

### 10.1 In scope (MVP)

- Three public pages: Home, About, Gallery
- Product catalog (browse-only)
- Services and brand story content
- Site navigation and footer
- Home hero promotion (informational)
- Admin CRUD for content (authenticated)
- Cloudinary media pipeline

### 10.2 Out of scope

Per `specs/domain/domain-model.md` and `specs/ui/flows.md`:

- Shopping cart and checkout
- User registration / login (public)
- Product detail pages
- Promo code redemption
- Search and filtering
- Newsletter signup
- On-site consultation booking (external link only)

Adding any of the above requires updates to domain, API, database, UI, and this architecture spec.

---

## 11. Implementation constraints

Agents and developers **must**:

1. Read relevant spec before coding (`AGENTS.md`)
2. Match API to `openapi.yaml` exactly
3. Match database to `schema.sql`
4. Match UI to Figma + `specs/ui/`
5. Use design tokens — no hardcoded colors/spacing
6. Generate tests for new behavior
7. Update specs before changing architecture

Agents and developers **must not**:

- Invent screens or API endpoints not in specs
- Hardcode secrets or commit credentials
- Bypass Auth MCP for admin routes
- Deploy without passing validation (per release skill)

---

## 12. Spec traceability matrix

| User-facing capability | UI spec | API endpoint | DB tables |
|------------------------|---------|--------------|-----------|
| Global nav + footer | `components.md` Nav, Footer | `GET /site-layout` | `navigation_*`, `businesses`, `business_locations` |
| Home page | `screens.md` Home | `GET /home` | `content_sections`, `promotions`, `service_presentations` |
| About page | `screens.md` About | `GET /about` | `brand_stories`, `people`, `content_sections` |
| Gallery catalog | `screens.md` Gallery | `GET /gallery` | `products`, `product_categories` |
| Services | `screens.md`, `components.md` | `GET /services?pageKey=` | `services`, `service_presentations` |
| Admin product CRUD | — | `POST/PATCH/DELETE /admin/products` | `products` |
| Media upload | `screens.md` assets note | `POST /admin/media-assets` | `media_assets` + Cloudinary |

---

## 13. Open decisions

| # | Decision | Owner | Blocks |
|---|----------|-------|--------|
| 1 | Production domain names | Product | Deployment |
| 2 | Canonical brand name (Our Blooms® vs Bloom & Co.) | Product | Legal copy |
| 3 | SSR vs ISR revalidation intervals | Architect | Performance tuning |
| 4 | RBAC roles for admin (security spec) | Security | Admin implementation |
| 5 | API rate limiting thresholds | Security | Production hardening |
| 6 | Consultation booking external URL | Product | About CTA |

---

## 14. Related documents

| Document | Path |
|----------|------|
| Agent workflow | `AGENTS.md` |
| Domain model | `specs/domain/domain-model.md` |
| Database schema | `specs/database/schema.sql` |
| REST API | `specs/api/openapi.yaml` |
| UI screens | `specs/ui/screens.md` |
| User flows | `specs/ui/flows.md` |
| Components | `specs/ui/components.md` |
| Design tokens | `specs/ui/design-tokens.json` |
| Architecture rules | `.cursor/rules/architecture.mdc` |
| Security rules | `.cursor/rules/security.mdc` |

---

## 15. Revision history

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2025-06-17 | Initial architecture specification |
