# MVP Implementation Plan — Sweet Flower Shop (Our Blooms®)

**Version:** 1.0  
**Status:** Ready for execution  
**Methodology:** Spec Driven Development (`AGENTS.md`)

---

## 1. Objective

Deliver an MVP of the Our Blooms® marketing site: three public pages (Home, About, Gallery), a display-only product catalog, and authenticated admin content APIs — conforming to all specifications in `specs/`.

**In scope:** Database, public REST API, admin REST API, Auth MCP, Cloudinary media, Next.js frontend, tests.  
**Out of scope for this plan:** Production deployment, public user auth, cart/checkout, admin UI (API-only admin for MVP).

**Implementation order** (per `README.md`): database → API → frontend. **Do not deploy** until release milestone is explicitly approved.

---

## 2. Specification inventory

All specs must be read before related tasks begin.

| Spec | Path | Governs |
|------|------|---------|
| UI screens | `specs/ui/screens.md` | Routes, sections, loading/error/empty states |
| UI components | `specs/ui/components.md` | Component inventory, catalog data |
| UI flows | `specs/ui/flows.md` | Navigation, CTAs, out-of-scope flows |
| Design tokens | `specs/ui/design-tokens.json` | Colors, typography, spacing, breakpoints |
| Domain model | `specs/domain/domain-model.md` | Entities, rules BR-001–BR-026 |
| Database | `specs/database/schema.sql` | PostgreSQL DDL + seed |
| API | `specs/api/openapi.yaml` | REST contract |
| Architecture | `specs/architecture/architecture.md` | Stack, layers, deployment topology |
| Security | `specs/security/security.md` | Auth MCP, RBAC, validation, audit |
| Figma (UI truth) | `HWEQuCe3AdGJHbbb5xH8w2` | Visual reference |

### 2.1 Spec gaps to resolve during M1

| Gap | Resolution task |
|-----|-----------------|
| `audit_logs` table in security spec but not in `schema.sql` | Add migration in M1 |
| `GET /admin/audit-logs` in security spec but not in `openapi.yaml` | Add to OpenAPI in M3 before implementation |
| Placeholder contact URLs (`hello@figma.com`) | Replace in seed/env before release readiness |
| Placeholder media URLs in seed | Replace with Cloudinary URLs in M4 |

---

## 3. Milestone overview

```mermaid
gantt
  title MVP Milestones (sequential dependencies)
  dateFormat YYYY-MM-DD
  section Foundation
  M0 Spec validation           :m0, 2025-06-17, 2d
  M1 Database and scaffold     :m1, after m0, 5d
  section Backend
  M2 Public API                :m2, after m1, 7d
  M3 Admin API and security    :m3, after m2, 7d
  M4 Media and Cloudinary      :m4, after m3, 4d
  section Frontend
  M5 Design system and shell   :m5, after m2, 5d
  M6 Public pages              :m6, after m5 m4, 8d
  section Quality
  M7 Integration and QA        :m7, after m6 m3, 5d
  M8 Release readiness         :m8, after m7, 3d
```

| Milestone | Name | Depends on | Primary owner |
|-----------|------|------------|---------------|
| **M0** | Spec validation | — | Planner / Architect |
| **M1** | Project scaffold & database | M0 | Backend / Architect |
| **M2** | Public read API | M1 | Backend |
| **M3** | Admin API & security | M2 | Backend / Security |
| **M4** | Media & Cloudinary | M3 | Backend |
| **M5** | Design system & app shell | M2 | UI (Frontend) |
| **M6** | Public pages | M4, M5 | UI (Frontend) |
| **M7** | Integration & QA | M3, M6 | QA |
| **M8** | Release readiness | M7 | Release |

---

## 4. Dependency graph

```mermaid
flowchart TD
  M0[M0 Spec validation]
  M1[M1 Database and scaffold]
  M2[M2 Public API]
  M3[M3 Admin API and security]
  M4[M4 Media and Cloudinary]
  M5[M5 Design system and shell]
  M6[M6 Public pages]
  M7[M7 Integration and QA]
  M8[M8 Release readiness]

  M0 --> M1
  M1 --> M2
  M2 --> M3
  M2 --> M5
  M3 --> M4
  M3 --> M7
  M4 --> M6
  M5 --> M6
  M6 --> M7
  M7 --> M8
```

**Critical path:** M0 → M1 → M2 → M3 → M4 → M6 → M7 → M8  
**Parallelizable after M2:** M3 (backend security) and M5 (frontend shell)

---

## 5. Milestones, tasks, and acceptance criteria

### M0 — Spec validation

**Goal:** Confirm specs are consistent and implementation-ready.

| ID | Task | Dependencies |
|----|------|--------------|
| M0-1 | Cross-check OpenAPI schemas against `schema.sql` column types | — |
| M0-2 | Cross-check `screens.md` section keys against `content_sections` seed | — |
| M0-3 | Cross-check product catalog (9 items) across `components.md`, domain model, seed | — |
| M0-4 | Document open product decisions (brand name, production URLs) in `product/` or accept defaults | — |
| M0-5 | Confirm Figma file access (`HWEQuCe3AdGJHbbb5xH8w2`) for UI implementation | — |

**Acceptance criteria:**
- [ ] No unresolved contradictions between API, database, and domain specs
- [ ] Spec gap list (§2.1) acknowledged with owners
- [ ] All agents have read relevant specs per `AGENTS.md`

---

### M1 — Project scaffold & database

**Goal:** Runnable monorepo skeleton and PostgreSQL schema applied with seed data.

| ID | Task | Dependencies |
|----|------|--------------|
| M1-1 | Create `apps/backend` FastAPI project structure (router / service / repository layers) | M0 |
| M1-2 | Create `apps/frontend` Next.js 15 App Router project structure | M0 |
| M1-3 | Configure local PostgreSQL and `DATABASE_URL` via env (no secrets in repo) | M1-1 |
| M1-4 | Implement Alembic (or equivalent) migration from `schema.sql` | M1-3 |
| M1-5 | Add `audit_logs` migration per `security.md` §7.3 | M1-4 |
| M1-6 | Run seed data from `schema.sql` | M1-4 |
| M1-7 | Add `mcp/auth-proxy/` stub package per architecture | M1-1 |
| M1-8 | Configure backend linting, formatting, and test runner | M1-1 |
| M1-9 | Configure frontend TypeScript strict, Tailwind, shadcn/ui baseline | M1-2 |

**Acceptance criteria:**
- [ ] `apps/backend` starts locally and connects to PostgreSQL
- [ ] All tables from `schema.sql` exist plus `audit_logs`
- [ ] Seed data present: 3 pages, 9 products, 3 services, business, nav items
- [ ] `apps/frontend` dev server starts on `localhost:3000`
- [ ] No credentials committed to repository

---

### M2 — Public read API

**Goal:** All public `GET` endpoints from `openapi.yaml` implemented and tested.

| ID | Task | Dependencies |
|----|------|--------------|
| M2-1 | SQLAlchemy models mapping to `schema.sql` | M1-4 |
| M2-2 | Repository layer for pages, products, services, business, navigation | M2-1 |
| M2-3 | Pydantic response schemas matching OpenAPI components | M2-1 |
| M2-4 | `GET /health` | M2-1 |
| M2-5 | `GET /site-layout` (nav, footer, business) | M2-2 |
| M2-6 | `GET /navigation-items` | M2-2 |
| M2-7 | `GET /pages`, `GET /pages/{pageKey}` | M2-2 |
| M2-8 | `GET /home` — aggregated HomePagePayload with promo + services | M2-2 |
| M2-9 | `GET /about` — AboutPagePayload with brand story | M2-2 |
| M2-10 | `GET /gallery` — GalleryPagePayload with products + services | M2-2 |
| M2-11 | `GET /products`, `GET /products/{id}`, category listing | M2-2 |
| M2-12 | `GET /services` with `pageKey` filter | M2-2 |
| M2-13 | `GET /promotions/active`, `GET /brand-story`, `GET /business` | M2-2 |
| M2-14 | Service layer enforces BR-001, BR-005, BR-013, BR-026 | M2-8–M2-10 |
| M2-15 | Public lists return only `is_active = true` records | M2-11 |
| M2-16 | CORS configured for local frontend origin | M2-4 |
| M2-17 | Unit tests: repositories and services | M2-2 |
| M2-18 | Integration tests: all public endpoints return OpenAPI-shaped JSON | M2-4–M2-13 |

**Acceptance criteria:**
- [ ] Every public path in `openapi.yaml` returns correct status and schema
- [ ] `GET /gallery` returns 9 products from seed; empty catalog scenario tested (BR-026)
- [ ] `GET /home` includes active promotion when seeded
- [ ] Home services ordered 1–3 with Home copy; Gallery services use Gallery copy
- [ ] Invalid `pageKey` returns `404`
- [ ] Integration test suite passes
- [ ] OpenAPI spec matches implemented routes (no drift)

---

### M3 — Admin API & security

**Goal:** Auth MCP authentication, RBAC, input validation, audit logging on all `/admin/*` routes.

| ID | Task | Dependencies |
|----|------|--------------|
| M3-1 | Update `openapi.yaml` with `GET /admin/audit-logs` per security spec | M0 |
| M3-2 | Implement Auth MCP JWT validation in `mcp/auth-proxy/` | M1-7 |
| M3-3 | FastAPI auth dependency — extract AuthContext from bearer token | M3-2 |
| M3-4 | RBAC middleware mapping operations to permissions (security §4.4) | M3-3 |
| M3-5 | Pydantic write schemas with `extra = forbid` and field validators | M2-3 |
| M3-6 | `GET/POST/PATCH/DELETE /admin/products` | M3-4, M3-5 |
| M3-7 | `PUT /admin/services/{id}/presentations` | M3-4, M3-5 |
| M3-8 | `POST/PATCH/DELETE /admin/promotions` | M3-4, M3-5 |
| M3-9 | `PATCH /admin/content-sections/{id}` | M3-4, M3-5 |
| M3-10 | Audit log writer — emit events per security §7.2 | M1-5, M3-6 |
| M3-11 | `GET /admin/audit-logs` with pagination (admin/viewer RBAC) | M3-10, M3-1 |
| M3-12 | Auth failure → `401`; RBAC failure → `403`; log `auth.failed` / `auth.denied` | M3-10 |
| M3-13 | Domain validations: unique product name, promo home_hero uniqueness (BR-005) | M3-6, M3-8 |
| M3-14 | Security tests: token required, role matrix, no auth bypass | M3-6–M3-9 |

**Acceptance criteria:**
- [ ] All `/admin/*` routes return `401` without valid Auth MCP JWT
- [ ] `editor` can create/update products; `editor` cannot delete products
- [ ] `admin` can delete products and promotions
- [ ] `viewer` can read audit logs; `editor` cannot
- [ ] Successful mutations create `audit_logs` rows with actor and resource
- [ ] Validation errors return `400` with `VALIDATION_ERROR` and field details
- [ ] No bearer tokens written to application logs
- [ ] Security test suite passes

---

### M4 — Media & Cloudinary

**Goal:** Secure media upload pipeline and production-ready asset URLs.

| ID | Task | Dependencies |
|----|------|--------------|
| M4-1 | Cloudinary SDK integration (server-side signed upload) | M3 |
| M4-2 | `POST /admin/media-assets` — multipart upload path with validation (security §6) | M4-1, M3-4 |
| M4-3 | MIME allowlist, magic-byte check, 10 MB limit, dimension bounds | M4-2 |
| M4-4 | Require `altText`; reject Figma MCP URLs in URL-registration path | M4-2 |
| M4-5 | Export Figma/design images to Cloudinary; update seed `media_assets.url` | M4-1, M0-5 |
| M4-6 | Re-link product and content section media to Cloudinary URLs | M4-5 |
| M4-7 | Upload rejection and success audit events | M4-2, M3-10 |
| M4-8 | Tests: invalid MIME, oversize file, missing alt text rejected | M4-2 |

**Acceptance criteria:**
- [ ] `editor` can upload JPEG/PNG/WebP; SVG and executables rejected
- [ ] Uploaded assets stored in environment-scoped Cloudinary folder
- [ ] `media_assets` records contain HTTPS Cloudinary delivery URLs only
- [ ] No `figma.com/api/mcp/asset` URLs in database after M4-6
- [ ] Public API returns valid image URLs renderable by frontend
- [ ] Upload tests pass

---

### M5 — Design system & app shell

**Goal:** Shared frontend foundation — tokens, layout, core components — without full pages.

| ID | Task | Dependencies |
|----|------|--------------|
| M5-1 | Map `design-tokens.json` to CSS variables / Tailwind theme extension | M1-9 |
| M5-2 | Install and configure shadcn/ui primitives (Button, etc.) | M5-1 |
| M5-3 | Implement `Nav` component per `components.md` | M5-2 |
| M5-4 | Implement `Nav Mobile` (hamburger open/closed) per flows.md | M5-3 |
| M5-5 | Implement `Footer` component | M5-2 |
| M5-6 | Implement `Button` with dot decoration and label variants | M5-2 |
| M5-7 | Root layout: fetch `GET /site-layout`, render Nav + Footer | M2-5, M5-3, M5-5 |
| M5-8 | API client module with typed responses (OpenAPI-aligned) | M2 |
| M5-9 | Loading skeleton components for hero, grid, content blocks | M5-2 |
| M5-10 | Error banner component with retry action | M5-2 |
| M5-11 | Component tests for Nav, Footer, Button | M5-3–M5-6 |

**Acceptance criteria:**
- [ ] No hardcoded colors or spacing — tokens only (`frontend.mdc`)
- [ ] Nav shows Gallery, About, Contact; Contact uses mailto from API
- [ ] Mobile nav opens/closes per flows.md mobile menu flow
- [ ] Footer shows "OB.", Miami FL, Contact link from API
- [ ] Root layout renders on a stub page with live API data
- [ ] Loading and error components match `screens.md` states

---

### M6 — Public pages

**Goal:** Implement `/`, `/about`, `/gallery` matching Figma and UI specs.

| ID | Task | Dependencies |
|----|------|--------------|
| M6-1 | **Home** — fetch `GET /home`; render all sections per `screens.md` | M5, M4 |
| M6-2 | Home hero + PromoSticker overlay | M6-1 |
| M6-3 | Home Who We Are + ABOUT US CTA → `/about` | M6-1 |
| M6-4 | Home carousel (5 images, decorative, no links — BR-022) | M6-1 |
| M6-5 | Home What We Do numbered services (3 items) | M6-1 |
| M6-6 | Home feature image + Work With Us CTA | M6-1 |
| M6-7 | **About** — fetch `GET /about`; Our story layout | M5, M4 |
| M6-8 | About author profile, 3-up grid, image breaker, narrative copy | M6-7 |
| M6-9 | About BOOK A CONSULTATION CTA (external target from API) | M6-7 |
| M6-10 | **Gallery** — fetch `GET /gallery` | M5, M4 |
| M6-11 | Gallery ProductGrid (9 products, name + price/Bunch) | M6-10 |
| M6-12 | Gallery service modules (3 rows, extended copy) | M6-10 |
| M6-13 | Gallery Work With Us + ABOUT US CTA | M6-10 |
| M6-14 | Gallery empty state: "No arrangements available" when `products: []` | M6-10 |
| M6-15 | Responsive layouts: Desktop 1280, Tablet 800, Mobile 375 | M6-1–M6-13 |
| M6-16 | Active nav route indication (BR-024) | M5-3 |
| M6-17 | Visual review against Figma `HWEQuCe3AdGJHbbb5xH8w2` | M6-15 |
| M6-18 | Page-level tests (render, navigation, CTA hrefs) | M6-1–M6-14 |

**Acceptance criteria:**
- [ ] Three routes render with correct content from API
- [ ] All CTAs navigate per `flows.md` CTA matrix
- [ ] Gallery shows 9 products with correct names and prices (BR-019 spelling preserved)
- [ ] Carousel images do not link to products or pages (BR-022)
- [ ] Promo sticker visible on Home only (BR-005)
- [ ] Loading skeletons shown while fetching; error banner with retry on failure
- [ ] Responsive behavior at three breakpoints
- [ ] Visual parity with Figma within token/convention constraints
- [ ] Page tests pass

---

### M7 — Integration & QA

**Goal:** End-to-end validation, coverage targets, spec conformance audit.

| ID | Task | Dependencies |
|----|------|--------------|
| M7-1 | E2E: Home → About via ABOUT US CTA (flow H1) | M6 |
| M7-2 | E2E: Nav → Gallery → About cross-navigation (flows G4) | M6 |
| M7-3 | E2E: Gallery catalog browse — 9 items, no checkout (flow G1, BR-001) | M6 |
| M7-4 | E2E: Contact nav opens mailto (flow H3) | M6 |
| M7-5 | API contract test: responses validate against OpenAPI schemas | M2, M3 |
| M7-6 | Verify 80% minimum test coverage (`testing.mdc`) | M2–M6 |
| M7-7 | Security checklist from `security.md` §12 | M3, M4 |
| M7-8 | Accessibility spot-check: alt text on images, semantic headings | M6 |
| M7-9 | Performance smoke: page load with SSR and API round-trips | M6 |
| M7-10 | Spec traceability audit against architecture §12 matrix | M6 |

**Acceptance criteria:**
- [ ] All E2E flows pass
- [ ] ≥ 80% code coverage on backend and frontend
- [ ] Security pre-production checklist complete
- [ ] No P0/P1 bugs open against acceptance criteria
- [ ] Traceability matrix verified: each UI capability has working API + data path

---

### M8 — Release readiness

**Goal:** Prepare for deployment without executing deploy (per project instructions).

| ID | Task | Dependencies |
|----|------|--------------|
| M8-1 | Replace placeholder contact email and consultation URL | M7 |
| M8-2 | Document environment variables for Vercel and Railway | M7 |
| M8-3 | Create Railway service config (API + PostgreSQL) — config only | M8-2 |
| M8-4 | Create Vercel project config for frontend — config only | M8-2 |
| M8-5 | Migration runbook (staging → production) | M8-3 |
| M8-6 | Rollback procedure documented | M8-5 |
| M8-7 | Final README update: setup, test, and run instructions | M7 |
| M8-8 | Release sign-off checklist | M7, M8-1–M8-7 |

**Acceptance criteria:**
- [ ] No placeholder Figma or example.com URLs in production config templates
- [ ] Env var documentation complete (names only in docs; values in secret stores)
- [ ] Deploy configs exist but **deploy not executed**
- [ ] Runbook and rollback documented
- [ ] Release sign-off checklist approved by stakeholder

---

## 6. Out of scope (MVP)

Do not implement without spec updates:

| Feature | Reference |
|---------|-----------|
| Shopping cart / checkout | `flows.md`, BR-001 |
| Public user authentication | `domain-model.md` |
| Product detail pages | BR-003 |
| Promo code redemption | BR-004 |
| Search / filtering | `flows.md` |
| Newsletter signup | `flows.md` |
| Admin web UI | Architecture — API-only admin for MVP |
| Production deployment | This plan — M8 prepares only |

---

## 7. Risks and mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Auth MCP integration complexity | Blocks M3 | Start auth-proxy early; stub JWT for local dev only in test env |
| Figma asset export volume | Blocks M4-5 | Prioritize hero, products, footer; batch Cloudinary upload |
| Spec drift during implementation | Rework | Contract tests in M7-5; no code without spec |
| View-seat Figma MCP rate limits | Design parity delay | Use exported assets; reference `specs/ui/` as primary |
| `audit_logs` / audit API spec gap | M3 delay | Resolve in M0/M3-1 before coding |

---

## 8. Definition of done (per task)

A task is **done** when:

1. Implementation matches the governing spec(s)
2. Unit and/or integration tests are written and passing
3. No secrets or hardcoded credentials introduced
4. Lint and type checks pass
5. Documented in PR with spec references

A milestone is **done** when all its acceptance criteria checkboxes are satisfied.

---

## 9. Agent assignment summary

| Agent / Skill | Primary milestones |
|---------------|-------------------|
| **Planner** | M0 |
| **Architect** | M0, M1 |
| **Backend** | M1, M2, M3, M4 |
| **UI (figma-ui)** | M5, M6 |
| **Security** | M3, M4 (review), M7-7 |
| **QA** | M7 |
| **Release** | M8 |

---

## 10. Related documents

| Document | Path |
|----------|------|
| Agent workflow | `AGENTS.md` |
| Architecture | `specs/architecture/architecture.md` |
| Security | `specs/security/security.md` |
| API | `specs/api/openapi.yaml` |
| Database | `specs/database/schema.sql` |
| Domain | `specs/domain/domain-model.md` |
| UI | `specs/ui/` |

---

## 11. Revision history

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2025-06-17 | Initial MVP implementation plan |
