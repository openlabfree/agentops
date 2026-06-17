# Security Specification — Sweet Flower Shop (Our Blooms®)

**Version:** 1.0  
**Status:** Approved for implementation planning  
**Sources:** `specs/architecture/architecture.md`, `specs/api/openapi.yaml`, `specs/domain/domain-model.md`, `.cursor/rules/security.mdc`

---

## 1. Purpose

This document defines security controls for the Our Blooms® platform. It covers authentication, authorization, input and upload validation, audit logging, and operational security requirements.

**Public visitors** browse the marketing site without authentication. **Administrators** manage content through authenticated `/admin/*` API routes only. Auth MCP is the sole identity provider.

Security changes require a spec update before implementation (`AGENTS.md`).

---

## 2. Security model overview

```mermaid
flowchart TB
  subgraph public [Public — No Auth]
    GET[GET /api/v1/* read endpoints]
  end

  subgraph protected [Protected — Auth MCP + RBAC]
    ADMIN[POST/PATCH/PUT/DELETE /admin/*]
  end

  subgraph controls [Security Controls]
    AuthMCP[Auth MCP token validation]
    RBAC[Role-based access control]
    Validate[Input + upload validation]
    Audit[Audit logging]
  end

  GET --> Validate
  ADMIN --> AuthMCP
  AuthMCP --> RBAC
  RBAC --> Validate
  Validate --> Audit
```

### 2.1 Trust boundaries

| Boundary | Trust level | Controls |
|----------|-------------|----------|
| Public internet → Vercel (frontend) | Untrusted | SSR only; no secrets in client bundle |
| Public internet → Railway (API) | Untrusted | Validation, CORS, rate limiting (recommended) |
| Frontend → API (read) | Semi-trusted | HTTPS; no bearer token |
| Admin client → API (`/admin/*`) | Authenticated | Auth MCP JWT + RBAC |
| API → PostgreSQL | Trusted internal | Parameterized queries; least-privilege DB user |
| API → Cloudinary | Trusted external | Signed uploads; API secret server-side only |
| API → Auth MCP | Trusted external | Token introspection / JWKS validation |

### 2.2 Security principles

| Principle | Application |
|-----------|-------------|
| **Least privilege** | Roles grant minimum permissions; DB user has no superuser |
| **Defense in depth** | Validation at API, service, and database layers |
| **Fail closed** | Invalid/missing auth on `/admin/*` → `401`/`403`; never degrade to anonymous admin |
| **No secrets in repo** | Environment variables only (`.cursor/rules/security.mdc`) |
| **Single auth provider** | Auth MCP only — no parallel auth libraries |

---

## 3. Authentication — Auth MCP

### 3.1 Scope

| Surface | Authentication |
|---------|----------------|
| Public pages (`/`, `/about`, `/gallery`) | None |
| Public API (`GET /api/v1/*` except admin) | None |
| Admin API (`/api/v1/admin/*`) | **Required** — Bearer JWT via Auth MCP |
| Frontend admin UI (future) | Token obtained through Auth MCP flow |

There is **no public user registration, login, or session** in MVP scope.

### 3.2 Integration architecture

Auth validation occurs in `mcp/auth-proxy/` (architecture boundary) and is invoked by FastAPI middleware or dependency injection before admin route handlers execute.

```mermaid
sequenceDiagram
  participant C as Admin Client
  participant A as FastAPI
  participant P as auth-proxy
  participant M as Auth MCP

  C->>A: POST /admin/products + Authorization Bearer
  A->>P: Validate token
  P->>M: Introspect / verify JWT
  M-->>P: Claims (sub, roles, exp)
  P-->>A: AuthContext
  A->>A: RBAC check
  alt authorized
    A-->>C: 201 Created
  else forbidden
    A-->>C: 403 Forbidden
  end
```

### 3.3 Token requirements

| Requirement | Rule |
|-------------|------|
| Scheme | `Authorization: Bearer <token>` per OpenAPI `bearerAuth` |
| Format | JWT (RS256 or algorithm mandated by Auth MCP) |
| Expiry | Tokens past `exp` → `401 Unauthorized` |
| Issuer | Must match Auth MCP configured issuer (`AUTH_MCP_ISSUER`) |
| Audience | Must match API audience (`AUTH_MCP_AUDIENCE`) |
| Clock skew | Maximum 60 seconds tolerance |
| Revocation | Honor Auth MCP revocation / denylist when available |

### 3.4 AuthContext (claims used by API)

After successful validation, the API attaches an **AuthContext** to the request:

| Field | Source | Usage |
|-------|--------|-------|
| `subject` | JWT `sub` | Audit log actor ID |
| `email` | JWT `email` (if present) | Audit log actor display |
| `roles` | JWT `roles` or mapped claim | RBAC evaluation |
| `tokenId` | JWT `jti` (if present) | Revocation correlation |

### 3.5 Error responses

| Condition | HTTP | Error code |
|-----------|------|------------|
| Missing `Authorization` header | 401 | `UNAUTHORIZED` |
| Malformed token | 401 | `INVALID_TOKEN` |
| Expired token | 401 | `TOKEN_EXPIRED` |
| Invalid signature / issuer / audience | 401 | `INVALID_TOKEN` |
| Valid token, insufficient role | 403 | `FORBIDDEN` |
| Auth MCP unavailable | 503 | `AUTH_SERVICE_UNAVAILABLE` |

Error bodies use the OpenAPI `Error` schema. **Do not leak** token validation internals in `message` (log details server-side only).

### 3.6 Environment variables

| Variable | Component | Purpose |
|----------|-----------|---------|
| `AUTH_MCP_ISSUER` | auth-proxy | Expected JWT issuer |
| `AUTH_MCP_AUDIENCE` | auth-proxy | Expected audience |
| `AUTH_MCP_JWKS_URL` | auth-proxy | Public keys for signature verification |
| `AUTH_MCP_INTROSPECT_URL` | auth-proxy | Optional token introspection endpoint |

Values are **never** committed to the repository.

### 3.7 Prohibited practices

- Bypassing auth middleware for admin routes (including "temporary" debug flags)
- Accepting API keys or static tokens as substitute for Auth MCP JWT
- Storing refresh tokens or JWTs in localStorage on public marketing pages
- Logging full bearer tokens

---

## 4. Authorization — RBAC

### 4.1 Roles

Three roles are defined for MVP admin access. Roles are assigned in Auth MCP and conveyed via JWT claims.

| Role | Description | Typical assignee |
|------|-------------|------------------|
| `viewer` | Read-only access to admin audit logs and content state | Stakeholder, QA |
| `editor` | Create/update catalog, content, media, promotions | Content manager |
| `admin` | Full editor permissions plus delete operations | Shop owner, lead |

**Role hierarchy:** `admin` ⊃ `editor` ⊃ `viewer` (higher roles inherit lower permissions).

### 4.2 Permissions

Permissions are granular actions mapped to OpenAPI admin operations.

| Permission | Description |
|------------|-------------|
| `catalog:read` | List/read products (admin view) |
| `catalog:write` | Create/update products |
| `catalog:delete` | Delete products |
| `content:write` | Update content sections |
| `services:write` | Upsert service presentations |
| `promotions:write` | Create/update promotions |
| `promotions:delete` | Delete promotions |
| `media:write` | Register media assets (triggers Cloudinary upload) |
| `audit:read` | Query audit logs |

### 4.3 Role → permission matrix

| Permission | viewer | editor | admin |
|------------|:------:|:------:|:-----:|
| `catalog:read` | ✓ | ✓ | ✓ |
| `catalog:write` | | ✓ | ✓ |
| `catalog:delete` | | | ✓ |
| `content:write` | | ✓ | ✓ |
| `services:write` | | ✓ | ✓ |
| `promotions:write` | | ✓ | ✓ |
| `promotions:delete` | | | ✓ |
| `media:write` | | ✓ | ✓ |
| `audit:read` | ✓ | | ✓ |

### 4.4 Endpoint → permission mapping

| OpenAPI operation | Method | Path | Required permission |
|-------------------|--------|------|---------------------|
| `adminListProducts` | GET | `/admin/products` | `catalog:read` |
| `adminGetProduct` | GET | `/admin/products/{productId}` | `catalog:read` |
| `adminCreateProduct` | POST | `/admin/products` | `catalog:write` |
| `adminUpdateProduct` | PATCH | `/admin/products/{productId}` | `catalog:write` |
| `adminDeleteProduct` | DELETE | `/admin/products/{productId}` | `catalog:delete` |
| `adminUpsertServicePresentation` | PUT | `/admin/services/{serviceId}/presentations` | `services:write` |
| `adminCreatePromotion` | POST | `/admin/promotions` | `promotions:write` |
| `adminUpdatePromotion` | PATCH | `/admin/promotions/{promotionId}` | `promotions:write` |
| `adminDeletePromotion` | DELETE | `/admin/promotions/{promotionId}` | `promotions:delete` |
| `adminUpdateContentSection` | PATCH | `/admin/content-sections/{sectionId}` | `content:write` |
| `adminCreateMediaAsset` | POST | `/admin/media-assets` | `media:write` |

RBAC is enforced **after** authentication and **before** service layer execution. Default deny: unmapped operations require `admin` role.

### 4.5 Public endpoint hardening

Public `GET` endpoints must not expose:

- Inactive records when `includeInactive` is not authorized (query param reserved for authenticated admin clients only on public list endpoints — public routes always return `is_active = true`)
- Draft or unpublished content flags (not in MVP schema; if added later, filter server-side)
- Internal IDs beyond UUID (no sequential integer leaks)

---

## 5. Input validation

### 5.1 Validation layers

```mermaid
flowchart LR
  Client[Client request] --> API[Pydantic schema validation]
  API --> Service[Service business rules]
  Service --> DB[PostgreSQL constraints]
```

All layers must pass. API validation is authoritative for request rejection; database constraints are the last line of defense.

### 5.2 API request validation (FastAPI / Pydantic)

| Rule | Requirement |
|------|-------------|
| Contract | Request/response shapes match `specs/api/openapi.yaml` |
| Unknown fields | Reject unknown JSON properties on write endpoints (`extra = forbid`) |
| String fields | Trim whitespace; reject empty required strings |
| UUIDs | Validate format on path/query parameters |
| Enums | Reject values outside OpenAPI enums (`PageKey`, `NavigationTargetType`, etc.) |
| Money | `priceAmount > 0`; `priceCurrency` ISO 4217 `[A-Z]{3}` |
| Promotion | `discountPercent` 0–100 when present |
| Pagination | Max page size 100 when pagination is added |
| Content length | Reasonable max lengths (see §5.4) |

### 5.3 Domain validation (service layer)

Enforce business rules from `specs/domain/domain-model.md`:

| Entity | Service-layer check |
|--------|---------------------|
| Product | Unique name per category; positive price; active image reference exists |
| Service presentation | `displayOrder` 1–3 required for Home page key; unique per page |
| Promotion | At most one active `home_hero` promotion per business (BR-005) |
| Navigation target | `internal_route` values must resolve to defined pages |
| Contact channel | Valid email format for `email` type; valid URL for `external_url` |
| Media asset | URL must not match Figma MCP asset host pattern in production |

### 5.4 Field length limits

| Field | Max length |
|-------|------------|
| Product name | 200 |
| Service title | 200 |
| Content section headline | 500 |
| Content section body | 10,000 |
| Promotion offer text | 500 |
| Alt text | 500 |
| URL | 2,048 |

### 5.5 Database validation

PostgreSQL `CHECK` constraints in `specs/database/schema.sql` are authoritative at persistence. Application must not rely solely on DB errors — validate before insert/update and return `400 Bad Request` with structured errors.

### 5.6 Frontend validation

| Rule | Requirement |
|------|-------------|
| Admin forms | Mirror API constraints client-side for UX |
| Public site | Read-only; no user-submitted forms in MVP |
| Output encoding | React default escaping; no `dangerouslySetInnerHTML` without sanitization |
| Links | Validate `mailto:` and external URLs from API before render |

### 5.7 Injection prevention

| Vector | Mitigation |
|--------|------------|
| SQL injection | SQLAlchemy parameterized queries only; no raw string concatenation |
| XSS | React escaping; Content Security Policy on Vercel |
| SSRF (media URL) | Block private IP ranges and localhost in production URL registration |
| Path traversal | UUID path params only; no filesystem paths from user input |

### 5.8 Validation error response

```json
{
  "code": "VALIDATION_ERROR",
  "message": "Request validation failed",
  "details": {
    "fields": {
      "priceAmount": "Must be greater than 0"
    }
  }
}
```

HTTP `400`. Do not include stack traces in responses.

---

## 6. Upload validation

Media uploads flow: **Admin client → FastAPI → Cloudinary → `media_assets` record**.

### 6.1 Allowed content types

| MIME type | Extensions | Use case |
|-----------|------------|----------|
| `image/jpeg` | `.jpg`, `.jpeg` | Photos |
| `image/png` | `.png` | Photos, graphics |
| `image/webp` | `.webp` | Optimized photos |
| `image/gif` | `.gif` | Animated (rare; allowed with size limits) |

**Rejected:** SVG (XSS risk), PDF, video, executables, `application/octet-stream` without verified image magic bytes.

### 6.2 Size limits

| Limit | Value |
|-------|-------|
| Max file size | 10 MB |
| Max dimensions | 8,192 × 8,192 pixels |
| Min dimensions | 100 × 100 pixels |

### 6.3 Upload pipeline checks

| Step | Check |
|------|-------|
| 1. Auth | `media:write` permission |
| 2. MIME | Declared `Content-Type` in allowlist |
| 3. Magic bytes | File header matches declared MIME (libmagic or equivalent) |
| 4. Size | Content-Length within limit |
| 5. Dimensions | Image decode confirms width/height within bounds |
| 6. Alt text | Required non-empty string ≤ 500 chars |
| 7. Filename | Sanitize; strip path components; no null bytes |
| 8. Cloudinary | Upload via signed server-side API only |
| 9. URL storage | Persist Cloudinary HTTPS URL only; reject user-supplied arbitrary URLs on create unless `adminCreateMediaAsset` is URL-register flow |

For `POST /admin/media-assets` (URL registration flow per OpenAPI): validate URL is HTTPS, host is Cloudinary delivery domain or approved CDN, not Figma MCP or internal networks.

### 6.4 Prohibited URLs (production)

Reject registration of URLs matching:

| Pattern | Reason |
|---------|--------|
| `figma.com/api/mcp/asset/*` | Expiring Figma MCP assets (domain rule) |
| `localhost`, `127.0.0.1`, `10.*`, `172.16-31.*`, `192.168.*` | SSRF / non-public |
| Non-HTTPS | Transport security |

### 6.5 Cloudinary security

| Control | Requirement |
|---------|-------------|
| API secret | Server-side only; never exposed to frontend |
| Upload preset | Unsigned uploads disabled; signed uploads from API |
| Folder | Dedicated folder prefix per environment (e.g. `our-blooms/prod/`) |
| Transformations | Whitelist allowed transforms; no user-controlled raw transformation strings |
| Access control | Cloudinary resources restricted to `authenticated` or `public` as appropriate |

### 6.6 Upload failure responses

| Condition | HTTP | Code |
|-----------|------|------|
| Wrong MIME | 400 | `INVALID_FILE_TYPE` |
| File too large | 413 | `FILE_TOO_LARGE` |
| Missing alt text | 400 | `VALIDATION_ERROR` |
| Cloudinary failure | 502 | `UPLOAD_FAILED` |

---

## 7. Audit logging

### 7.1 Purpose

Record **who** performed **what** administrative action on **which resource**, **when**, and **from where**. Supports accountability, incident response, and compliance with least-privilege review.

### 7.2 Events to audit

All mutating `/admin/*` operations must emit an audit event **after** successful authorization and **on both success and failure** of the mutation attempt.

| Event type | Trigger |
|------------|---------|
| `product.created` | `adminCreateProduct` success |
| `product.updated` | `adminUpdateProduct` success |
| `product.deleted` | `adminDeleteProduct` success |
| `service_presentation.upserted` | `adminUpsertServicePresentation` success |
| `promotion.created` | `adminCreatePromotion` success |
| `promotion.updated` | `adminUpdatePromotion` success |
| `promotion.deleted` | `adminDeletePromotion` success |
| `content_section.updated` | `adminUpdateContentSection` success |
| `media_asset.created` | `adminCreateMediaAsset` success |
| `auth.denied` | RBAC `403` on admin route |
| `auth.failed` | `401` on admin route (invalid token) |
| `upload.rejected` | Upload validation failure |

Public `GET` requests are **not** audited per event (volume); aggregate access logs via Railway/Vercel suffice.

### 7.3 Audit record schema

Persist audit records in PostgreSQL table `audit_logs` (append-only).

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key |
| `occurred_at` | TIMESTAMPTZ | Event timestamp (UTC) |
| `event_type` | TEXT | Dot-notation event type |
| `actor_subject` | TEXT | JWT `sub`; `anonymous` for auth failures without subject |
| `actor_email` | TEXT | Nullable; from JWT |
| `actor_roles` | TEXT[] | Roles at time of action |
| `resource_type` | TEXT | e.g. `product`, `promotion` |
| `resource_id` | UUID | Nullable; target entity ID |
| `action` | TEXT | `create`, `update`, `delete`, `deny` |
| `outcome` | TEXT | `success`, `failure` |
| `http_method` | TEXT | Request method |
| `http_path` | TEXT | Request path |
| `client_ip` | INET | Source IP (from `X-Forwarded-For` when trusted) |
| `user_agent` | TEXT | Truncated to 500 chars |
| `request_id` | UUID | Correlation ID for distributed tracing |
| `metadata` | JSONB | Sanitized diff summary; no secrets or full tokens |

**Immutability:** No `UPDATE` or `DELETE` on `audit_logs` via application API. Retention policy handles archival.

### 7.4 Metadata guidelines

| Include | Exclude |
|---------|---------|
| Changed field names | Bearer tokens |
| Previous/new values for non-sensitive fields | Passwords, API secrets |
| Validation error codes | Full request bodies with PII |
| Cloudinary `public_id` | Cloudinary API secret |

### 7.5 Query access

| Role | Access |
|------|--------|
| `viewer` | `GET /admin/audit-logs` (read-only, to be added to OpenAPI when implemented) |
| `admin` | Full audit log read |
| `editor` | No audit log access |

Audit log endpoint is authenticated and RBAC-protected. Results paginated; max 100 records per page.

### 7.6 Retention and archival

| Environment | Retention |
|-------------|-----------|
| Production | 90 days online; archive to cold storage after |
| Staging | 30 days |
| Local | Developer discretion |

### 7.7 Logging infrastructure

| Log type | Destination | Contents |
|----------|-------------|----------|
| Audit events | PostgreSQL `audit_logs` | Structured admin actions |
| Application logs | Railway stdout | Errors, auth failures (no tokens) |
| Access logs | Railway / Vercel | HTTP access, rate limit triggers |

---

## 8. Transport and network security

| Control | Requirement |
|---------|-------------|
| TLS | HTTPS enforced on Vercel and Railway; HSTS in production |
| CORS | `CORS_ORIGINS` allowlist — Vercel frontend domains only |
| Cookies | No auth cookies on public site in MVP |
| Headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, CSP on frontend |
| Rate limiting | Recommended: 100 req/min per IP on public API; 30 req/min on `/admin/*` |

---

## 9. Secrets and configuration

### 9.1 Prohibited

- Hardcoding secrets in source, specs, tests, or client bundles
- Committing `.env` files
- Exposing `CLOUDINARY_API_SECRET`, `DATABASE_URL`, or Auth MCP keys to frontend
- Logging secrets or bearer tokens

### 9.2 Required practices

- Environment variables per environment (local, staging, production)
- Secret rotation capability for Cloudinary and database credentials
- Separate credentials per environment
- CI secrets via platform secret stores (Vercel, Railway)

---

## 10. Security testing requirements

| Test type | Scope |
|-----------|-------|
| Unit | Pydantic validation; RBAC permission matrix; URL rejection rules |
| Integration | Admin routes return `401` without token; `403` with wrong role |
| Integration | Audit record created on product create/update/delete |
| Integration | Upload rejects invalid MIME and oversize files |
| E2E | Public routes accessible without auth; admin routes blocked |

Security tests are mandatory before production deployment (`AGENTS.md` — generate tests).

---

## 11. Incident response (summary)

| Severity | Example | Response |
|----------|---------|----------|
| Critical | Auth bypass, secret leak | Rotate credentials; disable admin routes; post-mortem |
| High | Sustained admin `403`/`401` spike | Review audit logs; check Auth MCP status |
| Medium | Upload abuse | Tighten rate limits; review Cloudinary usage |
| Low | Validation error spike | Review client integration |

Audit logs and Railway/Vercel access logs are primary investigation sources.

---

## 12. Compliance checklist (pre-production)

- [ ] Auth MCP integrated; no admin route bypass
- [ ] RBAC enforced on all `/admin/*` operations per §4.4
- [ ] Pydantic `extra = forbid` on write schemas
- [ ] Upload MIME, size, magic-byte validation active
- [ ] Figma MCP URLs blocked in production media registration
- [ ] `audit_logs` table migrated; mutations emit events
- [ ] CORS restricted to production frontend origin
- [ ] All secrets in environment variables
- [ ] Security test suite passing
- [ ] No tokens or secrets in application logs

---

## 13. Related documents

| Document | Path |
|----------|------|
| Architecture | `specs/architecture/architecture.md` |
| OpenAPI (admin routes) | `specs/api/openapi.yaml` |
| Database schema | `specs/database/schema.sql` |
| Domain validations | `specs/domain/domain-model.md` |
| Security rules | `.cursor/rules/security.mdc` |

---

## 14. Revision history

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2025-06-17 | Initial security specification |
