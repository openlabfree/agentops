# Domain Model — Sweet Flower Shop (Our Blooms®)

Derived from UI specifications in `specs/ui/`.  
No product PRD or database spec exists yet; this model reflects **what the current design exposes** plus minimal structural inference needed for a coherent domain. Entities marked *future* are not represented in UI and must not be implemented without a spec update.

**Sources:**
- `specs/ui/screens.md`
- `specs/ui/components.md`
- `specs/ui/flows.md`
- `specs/ui/design-tokens.json`

---

## Domain overview

Our Blooms® is a boutique floral business based in **Miami, FL**. The application is a **marketing and catalog site**: visitors browse seasonal arrangements, learn about services and brand story, and are directed to contact or book a consultation through external channels. There is **no e-commerce, authentication, or order management** in the current design.

```mermaid
erDiagram
    Business ||--|| BrandIdentity : has
    Business ||--|| BusinessLocation : operates_at
    Business ||--o{ ContactChannel : reachable_via
    Business ||--|| BrandStory : tells
    BrandStory ||--|| Person : founded_by
    BrandStory ||--o{ Person : honors
    Business ||--o{ Service : offers
    Business ||--o{ ProductCategory : organizes
    ProductCategory ||--o{ Product : contains
    Product ||--|| Money : priced_at
    Business ||--o| Promotion : may_display
    Site ||--o{ Page : comprises
    Page ||--o{ ContentSection : contains
    ContentSection ||--o{ MediaAsset : includes
    ContentSection ||--o{ CallToAction : may_have
    Site ||--o{ NavigationItem : exposes
    CallToAction }o--|| NavigationTarget : points_to
```

---

## Business entities

### Business
The floral shop operating the site.

| Attribute | Value (from UI) | Notes |
|-----------|-----------------|-------|
| tradeName | Our Blooms® | Primary brand on nav, logo, copy |
| alternateName | Bloom & Co. | Used in About narrative copy |
| monogram | OB. | Footer display |
| tagline | "help you find your floral story" | Home Who We Are headline |

### BrandIdentity
Visual and verbal identity constraints tied to design tokens.

| Attribute | Source |
|-----------|--------|
| displayFont | Caprasimo |
| bodyFont | Outfit |
| primaryAccentColor | #FFC800 |
| registeredMark | ® on "Our Blooms" |

### BusinessLocation
Physical presence shown in footer.

| Attribute | Value |
|-----------|-------|
| city | Miami |
| state | FL |
| displayLabel | "Miami, FL" |

### ContactChannel
Ways a visitor reaches the business.

| Attribute | Value | Channel type |
|-----------|-------|--------------|
| email | hello@figma.com *(placeholder)* | mailto (nav Contact) |
| contactLink | external URL *(placeholder)* | footer Contact |

### Person
Individuals referenced in brand content.

| Name | Role | Context |
|------|------|---------|
| Lily Smith | Owner | About author profile; founder |
| Teresa | — | Honored aunt; co-inspiration for founding |
| Beth | — | Honored aunt; co-inspiration for founding |

### BrandStory
Narrative content on the About page.

| Attribute | Content summary |
|-----------|-----------------|
| foundingReason | Founded in honor of Lily Smith's aunts Teresa and Beth |
| origin | Oregon flower farm; floral design passion |
| growth | From humble beginnings to beloved local destination |
| legacyBrandReference | "Bloom & Co." as expression of lifelong passion |

### Service
A floral offering the business provides. **Three canonical services** appear across Home and Gallery.

| # | Title | Home description (summary) | Gallery description (summary) |
|---|-------|---------------------------|------------------------------|
| 1 | Floral Installations | Living art for homes, businesses, and events | Clean, contemporary designs for gatherings and events |
| 2 | Native Plant Arrangements | Floral experiences for private and public spaces | Locally sourced flora for home elegance |
| 3 | Custom Floral Concepts | Personal, exquisitely simple arrangements | Personal and exquisitely simple custom builds |

Each service has an associated **image** (MediaAsset). Home also assigns a **display order** (1, 2, 3).

### ProductCategory
Grouping for catalog items.

| Name | UI label | Page |
|------|----------|------|
| Seasonal Arrangements | SEASONAL ARRANGEMENTS | Gallery |

### Product
A browsable seasonal arrangement (sold per bunch). **Catalog is fixed at 9 items** in current design.

| Name | Price (USD) | Price unit |
|------|-------------|------------|
| Dawn Bloom | 55 | /Bunch |
| Solstice Stems | 30 | /Bunch |
| Whisper GreenS | 120 | /Bunch |
| Clarity PetalS | 55 | /Bunch |
| River Stone | 30 | /Bunch |
| Moonlit Meadow | 120 | /Bunch |
| Ember Leaf | 55 | /Bunch |
| Skyline Bloom | 75 | /Bunch |
| Still Waters | 250 | /Bunch |

Each product has a **name**, **unit price**, **price unit** (`Bunch`), and **hero image**.

### Money
Monetary value for display pricing.

| Attribute | Constraint |
|-----------|------------|
| amount | Positive decimal |
| currency | USD (inferred from `$` prefix) |
| unitLabel | `Bunch` |

### Promotion
Marketing offer shown on Home hero (informational only).

| Attribute | Value |
|-----------|-------|
| badgeLabel | New |
| offerText | 10% Off Your First Order |
| qualifierLabel | Special |
| placement | Home hero PromoSticker overlay |
| hasRedemptionFlow | false |

### Page
A routable screen in the site.

| Route | Title | Purpose |
|-------|-------|---------|
| `/` | Home | Landing, services overview, promo |
| `/about` | ABOUT | Brand story, founder, consultation CTA |
| `/gallery` | Gallery | Product catalog, services detail, CTA |

### ContentSection
A logical block within a page (maps to UI sections).

| Section ID | Page(s) | Purpose |
|------------|---------|---------|
| hero | Home | Logo, hero image, promo sticker |
| who-we-are | Home | Brand intro + ABOUT US CTA |
| carousel | Home | Decorative floral image scroll (5 images) |
| what-we-do | Home | Services numbered list |
| feature-image | Home | Full-width showcase image |
| work-with-us | Home, Gallery | Event CTA block |
| page-header | About, Gallery | H1 page title |
| our-story | About | Founder, narrative, image grid, consultation CTA |
| seasonal-arrangements | Gallery | Product grid |
| services | Gallery | Service modules with extended copy |

### MediaAsset
Image or visual used in content (hero, carousel slide, product photo, portrait, footer background).

| Attribute | Notes |
|-----------|-------|
| altText | Required for accessibility (present in Figma export) |
| aspectRatio | Varies by placement |
| borderRadius | lg (30px) typical for photos |

### NavigationItem
Primary site navigation entry.

| Label | Target type | Target |
|-------|-------------|--------|
| Gallery | internal route | `/gallery` |
| About | internal route | `/about` |
| Contact | external | mailto email |

Logo ("Our Blooms®") links to Home (`/`) by convention (not explicit in Figma; standard web pattern — confirm in product spec if needed).

### CallToAction
Button prompting user action.

| Label | Source section(s) | Target |
|-------|-------------------|--------|
| ABOUT US | Home (×2), Gallery work-with-us | `/about` |
| BOOK A CONSULTATION | About our-story | external booking URL *(TBD)* |

### NavigationTarget
Destination for a CTA or nav item.

| Type | Examples |
|------|----------|
| internalRoute | `/`, `/about`, `/gallery` |
| mailto | Contact email |
| externalUrl | Footer contact, consultation booking |

---

## Relationships

| From | Relationship | To | Cardinality | Notes |
|------|--------------|-----|-------------|-------|
| Business | has | BrandIdentity | 1:1 | |
| Business | operates at | BusinessLocation | 1:1 | Single location shown |
| Business | reachable via | ContactChannel | 1:N | Email + footer link |
| Business | tells | BrandStory | 1:1 | |
| BrandStory | founded by | Person (Lily Smith) | N:1 | Owner |
| BrandStory | honors | Person (Teresa, Beth) | 1:N | Aunts |
| Business | offers | Service | 1:3 | Fixed trio in design |
| Business | organizes via | ProductCategory | 1:N | One category in design |
| ProductCategory | contains | Product | 1:N | 9 products |
| Product | priced at | Money | 1:1 | Per bunch |
| Business | may display | Promotion | 0:1 | Home only |
| Site | comprises | Page | 1:3 | |
| Page | contains | ContentSection | 1:N | Ordered sections |
| ContentSection | includes | MediaAsset | 0:N | |
| ContentSection | may have | CallToAction | 0:N | |
| Service | illustrated by | MediaAsset | 1:1 per presentation | Different images per page context |
| Product | illustrated by | MediaAsset | 1:1 | Product card image |
| NavigationItem | points to | NavigationTarget | N:1 | |

### Cross-page content relationships

- **Service** entities are the **same three offerings** on Home (`ServiceListItem`) and Gallery (`ServiceModule`), but **descriptions differ** — treat as content variants per page context, not separate services.
- **Work with us** `ContentSection` is **reused** on Home and Gallery with identical copy; Gallery adds ABOUT US CTA, Home sections use ABOUT US in Who We Are and Work With Us.

---

## Validations

### Business / Brand

| Field | Rule |
|-------|------|
| tradeName | Required; must include ® where displayed as "Our Blooms®" |
| BusinessLocation.city | Required non-empty string |
| BusinessLocation.state | Required; 2-letter US state code inferred from "FL" |

### ContactChannel

| Field | Rule |
|-------|------|
| email | Valid email format when production placeholder is replaced |
| contactLink | Valid absolute URL when production placeholder is replaced |

### Person

| Field | Rule |
|-------|------|
| name | Required non-empty |
| role | Optional; "Owner" when shown in AuthorProfile |

### Service

| Field | Rule |
|-------|------|
| title | Required; unique among the three canonical services |
| description | Required non-empty per page context |
| displayOrder | Integer 1–3 on Home; must be unique within Home list |

### Product

| Field | Rule |
|-------|------|
| name | Required; unique within ProductCategory |
| price.amount | Required; positive number |
| price.currency | Required; ISO 4217 (USD) |
| price.unitLabel | Required; `"Bunch"` in current catalog |
| image | Required for gallery display |

### ProductCategory

| Field | Rule |
|-------|------|
| name | Required; unique |

### Promotion

| Field | Rule |
|-------|------|
| offerText | Required when promotion is active |
| discountPercent | If parsed from "10%", must be 0–100 |

### Page / Navigation

| Field | Rule |
|-------|------|
| route | Required; must match `/`, `/about`, or `/gallery` |
| NavigationItem.label | Required; unique within nav |
| NavigationItem.target | Required; internal routes must resolve to defined Page |

### CallToAction

| Field | Rule |
|-------|------|
| label | Required non-empty |
| target | Required; must reference valid NavigationTarget |

### MediaAsset

| Field | Rule |
|-------|------|
| altText | Required for published content (accessibility) |
| url | Required; must not use expiring Figma MCP URLs in production |

### Catalog integrity

| Rule | Description |
|------|-------------|
| Gallery non-empty display | When products exist, grid shows all active products |
| Gallery empty state | When zero products, show "No arrangements available" (per screens spec) |

---

## Business rules

### Commerce & transactions

| ID | Rule |
|----|------|
| BR-001 | Products are **display-only**; no add-to-cart, checkout, or payment in current scope. |
| BR-002 | Prices are **indicative per bunch**; purchasing happens outside the site (contact/consultation). |
| BR-003 | No product detail pages; catalog item is the atomic unit of product information. |

### Promotions

| ID | Rule |
|----|------|
| BR-004 | The "10% Off Your First Order" promotion is **informational only**; no promo code entry or redemption flow. |
| BR-005 | Promotion appears **only on Home** hero (PromoSticker); not repeated on other pages. |

### Consultation & contact

| ID | Rule |
|----|------|
| BR-006 | Consultation booking is initiated from **About** via "BOOK A CONSULTATION" and routes to an **external** destination (URL TBD). |
| BR-007 | Contact is available via **nav mailto** and **footer external link** on all pages. |
| BR-008 | Placeholder contact values (`hello@figma.com`, `figma.com/sites`) must be replaced before production launch. |

### Content & brand

| ID | Rule |
|----|------|
| BR-009 | Both **Our Blooms®** and **Bloom & Co.** appear in About copy; preserve both names as designed until product resolves canonical legal entity. |
| BR-010 | Brand story honors **Teresa and Beth** as founding inspiration alongside owner **Lily Smith**. |
| BR-011 | Business origin narrative references **Oregon flower farm** heritage. |
| BR-012 | Footer always displays **Miami, FL** and **OB.** monogram on all pages. |

### Services

| ID | Rule |
|----|------|
| BR-013 | Exactly **three services** are offered; titles are fixed: Floral Installations, Native Plant Arrangements, Custom Floral Concepts. |
| BR-014 | Home presents services as a **numbered ordered list** (1, 2, 3). |
| BR-015 | Gallery presents the same services as **modules** with alternate (longer) marketing copy. |
| BR-016 | Services on Gallery are **informational**; no per-service CTA buttons. |

### Catalog

| ID | Rule |
|----|------|
| BR-017 | Gallery catalog section is labeled **SEASONAL ARRANGEMENTS**. |
| BR-018 | Current design specifies **9 products**; implementation may treat catalog as data-driven but must support the defined empty state. |
| BR-019 | Product names preserve design spelling (e.g. "Whisper GreenS", "Clarity PetalS"). |

### Navigation & UX

| ID | Rule |
|----|------|
| BR-020 | Primary navigation is **Gallery**, **About**, **Contact** on all pages. |
| BR-021 | **ABOUT US** CTA on Home and Gallery navigates to `/about`. |
| BR-022 | Home carousel images are **decorative**; they do not link to products or pages. |
| BR-023 | Mobile breakpoint uses **hamburger navigation**; desktop/tablet use horizontal nav. |
| BR-024 | Active nav route should be visually indicated (behavior spec; styling TBD in frontend). |

### Presentation states

| ID | Rule |
|----|------|
| BR-025 | Home, About: static content — no empty state. |
| BR-026 | Gallery: show loading skeleton (9 cards), error banner with retry, or empty catalog message per UI states spec. |

---

## Out of scope (*future* — not in UI specs)

Do not model or implement without product/database spec updates:

| Entity | Reason |
|--------|--------|
| Customer / User | No authentication |
| Order / Cart / LineItem | No checkout |
| Payment | No transactions |
| Inventory / Stock | Not displayed |
| PromoCode / Redemption | BR-004 |
| ConsultationAppointment | External booking only; no on-site scheduling |
| Review / Rating | Not in design |
| NewsletterSubscription | Not in design |
| SearchQuery / Filter | Not in design |

---

## Open questions for product spec

1. **Canonical legal name:** Our Blooms® vs Bloom & Co. — single entity or historical name?
2. **Production contact email** and **consultation booking URL**.
3. **Logo click behavior** — navigate to `/`?
4. **Catalog management:** static content vs CMS/API-backed products.
5. **Price changes:** who owns catalog updates and how often arrangements rotate seasonally.

---

## Traceability

| Domain entity | Primary UI spec reference |
|---------------|---------------------------|
| Product | `components.md` → Product, ProductGrid |
| Service | `screens.md` → What We Do, Gallery Services |
| BrandStory / Person | `screens.md` → About / Our story |
| Promotion | `components.md` → PromoSticker |
| Page / ContentSection | `screens.md` → Route map, sections |
| NavigationItem / CallToAction | `flows.md` → Navigation, CTA matrix |
| BusinessLocation | `components.md` → Footer |
| ContactChannel | `flows.md` → Contact flows |
