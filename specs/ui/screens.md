# Screen Definitions — Sweet Flower Shop (Our Blooms®)

Source: [Figma — sweet-flower](https://www.figma.com/design/HWEQuCe3AdGJHbbb5xH8w2/sweet-flower)

Each route is designed at three breakpoints: **Desktop** (1280px), **Tablet** (800px), **Mobile** (375px).

---

## Route map

| Route | Figma section | Desktop node | Purpose |
|-------|---------------|--------------|---------|
| `/` | Home | `1:52` | Landing / marketing homepage |
| `/about` | /about | `1:498` | Brand story and founder profile |
| `/gallery` | /gallery | `1:644` | Product catalog and services |

---

## Shared chrome (all screens)

Every screen includes:

1. **Nav** — fixed top bar with logo and links (Gallery, About, Contact)
2. **Footer** — full-width floral image, "OB." monogram, Miami FL + Contact

Mobile uses **Nav Mobile** (hamburger menu) instead of inline nav links.

---

## Home (`/`)

**Figma:** section `Home` (`1:244`), Desktop frame `1:52`

### Sections (top to bottom)

#### 1. Header / Hero
| Element | Content |
|---------|---------|
| Logo area | "Our Blooms®" over logo image |
| Hero image | Single rose, rounded container |
| Promo sticker | "New" / "10% Off Your First Order" / "Special" |

#### 2. Who We Are
| Element | Content |
|---------|---------|
| Eyebrow | "Who We Are" |
| Headline | "We're Our Blooms® and we're here to help you find your floral story." |
| CTA | Button → "ABOUT US" |

#### 3. Carousel
Horizontal scroll of 5 floral images (300×300, rounded). Images: pink roses, white rose, pink roses, white tulips, orchid.

#### 4. What We Do — Title
| Element | Content |
|---------|---------|
| Heading | "What We Do" |
| Subtext | "We bring a touch of that simple magic into your world." |
| Divider | Full-width rule |

#### 5. What We Do — Services (numbered list)
Ordered list of three services:

| # | Title | Description |
|---|-------|-------------|
| 1 | FLORAL INSTALLATIONS | Living art for homes, businesses, and events. |
| 2 | NATIVE PLANT ARRANGEMENTS | Whether it's a private retreat or a public space, we craft floral experiences that bloom beyond expectations. |
| 3 | CUSTOM FLORAL CONCEPTS | Your vision, our blooms. We build arrangements that are both personal and exquisitely simple. Whether it's a private retreat or a public space, we craft floral experiences that bloom beyond expectations. |

Each item: number, square image, title, description, divider.

#### 6. Feature image
Full-width purple flowers image, rounded, aspect ~3027:1896.

#### 7. Work With Us
| Element | Content |
|---------|---------|
| Eyebrow | "Work with us" |
| Headline | "Discover how we can add a touch of natural beauty to your next event." |
| CTA | Button → "ABOUT US" |

#### 8. Footer
Shared footer component.

### Responsive notes
- Desktop: full nav links visible, 3-column service layout centered
- Tablet: narrower content (720px inner), adjusted padding
- Mobile: hamburger nav, stacked layout, smaller buttons (~100px wide)

---

## About (`/about`)

**Figma:** section `/about` (`1:585`), Desktop frame `1:498`

### Sections (top to bottom)

#### 1. Page header
| Element | Content |
|---------|---------|
| Title | "ABOUT" (H1, uppercase) |

#### 2. Our story (two-column)
| Left column | Right column |
|-------------|--------------|
| Label: "Our story" | Author profile, narrative, images, CTA |

**Author profile:**
- Portrait image (person carrying flowers)
- "Lily smith" / "Owner"

**Headline:**
"Our Blooms was founded in honor of Lily Smith's loving aunts, Teresa and Beth."

**3-up image grid:** Peonies, pink flower, white flower

**Body copy (paragraph large):**
- Lily's journey from Oregon flower farm, passion for floral design
- "Bloom & Co." as expression of lifelong passion *(note: brand name varies between Our Blooms® and Bloom & Co. in copy — preserve as designed)*

**Image breaker:** Full-width bouquet image with light scrim overlay

**Closing copy:**
- Growth from humble beginnings
- "Discover how we can add a touch of natural beauty to your next event."

**CTA:** Button → "BOOK A CONSULTATION"

#### 3. Footer
Shared footer component.

### Responsive notes
- Desktop: side-by-side label + content (152px label column)
- Tablet: same structure, narrower images
- Mobile: label stacks above content; 3-up grid becomes vertical stack; Nav Mobile

---

## Gallery (`/gallery`)

**Figma:** section `/gallery` (`1:896`), Desktop frame `1:644`

### Sections (top to bottom)

#### 1. Page header
| Element | Content |
|---------|---------|
| Title | "Gallery" (H1) |

#### 2. Seasonal Arrangements
Two-column layout: left label "SEASONAL ARRANGEMENTS", right **ProductGrid** (9 items).

See `components.md` for full product catalog with names and prices.

#### 3. Services
Left label "Services", right column of three **ServiceModule** rows:

| Title | Description |
|-------|-------------|
| FLORAL INSTALLATIONS | We create clean, contemporary designs that elevate any environment, from intimate gatherings to grand events. |
| NATIVE PLANT ARRANGEMENTS | Our selection of locally sourced flora brings natural resilience and effortless elegance to your home. |
| CUSTOM FLORAL CONCEPTS | Your vision, our blooms. We build arrangements that are both personal and exquisitely simple. |

Each row: title + description (left), image (right), top border divider.

#### 4. Work With Us (CTA)
| Element | Content |
|---------|---------|
| Eyebrow | "Work with us" |
| Headline | "Discover how we can add a touch of natural beauty to your next event." |
| CTA | Button → "ABOUT US" |

#### 5. Footer
Shared footer component.

### Responsive notes
- Desktop: 3-column product grid
- Tablet/Mobile: grid reflows to fewer columns; service modules stack image below text on mobile

---

## States & behavior (spec-level)

| Screen | Loading | Error | Empty |
|--------|---------|-------|-------|
| Home | Skeleton for hero + carousel | Error banner, retry | N/A (static content) |
| About | Skeleton for author + images | Error banner, retry | N/A |
| Gallery | Skeleton grid (9 cards) | Error banner, retry | "No arrangements available" if catalog empty |

Navigation highlights active route in nav (not explicitly styled in Figma — implement with subtle weight or underline per frontend rules).

---

## Assets

Images are photographic fills in Figma. Implementation should source optimized assets from design exports; Figma MCP asset URLs are temporary (7-day expiry) and must not be hardcoded in production.
