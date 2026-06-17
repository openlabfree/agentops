# UI Components — Sweet Flower Shop (Our Blooms®)

Source: [Figma — sweet-flower](https://www.figma.com/design/HWEQuCe3AdGJHbbb5xH8w2/sweet-flower)  
Symbols defined in Figma frame `Styles` (node `1:1021`).

---

## Global / Layout

### Nav
| Property | Value |
|----------|-------|
| Figma symbol | `Nav` (`1:1136`) |
| Height | 82px (desktop/tablet), 70px (mobile closed) |
| Background | `color.background.primary` |
| Border | Bottom `1px solid` `color.border.divider` |
| Position | Fixed/sticky at top of viewport |

**Structure:**
- **Logo** (left): "Our Blooms®" — `typography.display.brand`
- **Nav items** (right): Gallery, About, Contact — `typography.caption.default`, gap 40px
- Contact is a `mailto:` link (`hello@figma.com` in design placeholder)

### Nav Mobile
| Property | Value |
|----------|-------|
| Figma symbol | `Nav Mobile` (`1:1123`) |
| Variants | `State=Closed` (`1:1132`), `State=Open` (`1:1124`) |
| Used on | Mobile breakpoint only (`375px` frame) |

**Closed state:** Logo left, hamburger icon right (`Icons/State=Hamburger`, `1:1143`)

**Open state:** Full overlay menu with close icon (`Icons/State=Close`, `1:1147`), nav links stacked

### Footer
| Property | Value |
|----------|-------|
| Figma | Shared across all screens |
| Layout | Full-width image container, rounded top corners (`radius.lg`) |
| Overlay | Gradient from transparent to `color.overlay.footerGradientEnd` |
| Padding top | 400px (creates image reveal area) |

**Structure:**
- **Monogram:** "OB." — `typography.display.footerMonogram`, `color.text.onDark`
- **Footer row:** Location (left) + Contact link (right) — `typography.caption.footer`

---

## Interactive

### Button
| Property | Value |
|----------|-------|
| Figma symbol | `Button` (`1:1048`) |
| Background | `color.accent.primary` (`#FFC800`) |
| Text | `color.text.body`, `typography.caption.default` |
| Padding | `8px 12px 6px` |
| Border radius | `radius.sm` (4px) |
| Leading decoration | 4px dot icon before label |

**Label variants (from screens):**
| Label | Used on |
|-------|---------|
| `ABOUT US` | Home, Gallery CTAs |
| `BOOK A CONSULTATION` | About page CTA |

---

## Content blocks

### PromoSticker
| Property | Value |
|----------|-------|
| Figma | Home hero overlay (`1:58`–`1:63`) |
| Position | Overlapping bottom-left of hero image |
| Shape | Circular/scalloped badge outline |

**Content:**
- "New" (uppercase caption)
- "10% Off Your First Order" (medium 24px)
- "Special" (small uppercase)

### SectionHeader
Two-column label + content pattern used on About and Gallery.

| Element | Typography | Color |
|---------|------------|-------|
| Side label | `typography.caption.default` | `color.text.caption` |
| Page title | `typography.heading.h1` | `color.text.headline` |

### ContentBlock (centered CTA pattern)
Used for "Who we are", "Work with us" sections.

| Element | Typography |
|---------|------------|
| Eyebrow | `typography.caption.default`, `color.text.caption` |
| Headline | `typography.heading.h2`, `color.text.headline` |
| CTA | `Button` component |

### ServiceListItem
Used on Home (numbered list) and Gallery (services module).

| Element | Typography |
|---------|------------|
| Number (Home only) | `typography.heading.h1` |
| Title | `typography.heading.h3`, uppercase |
| Description | `typography.body.default` |
| Image | Rounded (`radius.lg` or `radius.md`) |
| Separator | `Divider` — 1px `color.border.divider` |

### ImageCarousel
| Property | Value |
|----------|-------|
| Figma | Home `Carousel` (`1:70`) |
| Item size | 300×300px |
| Gap | 20px |
| Scroll | Horizontal overflow |
| Item count | 5 images |
| Border radius | `radius.lg` |

### HeroImage
Large rounded image with optional overlay content (sticker on Home).

| Property | Value |
|----------|-------|
| Height | ~570px (desktop) |
| Border radius | `radius.lg` |
| Object fit | cover |

### AuthorProfile
About page block (`1:504`).

| Element | Details |
|---------|---------|
| Portrait image | ~446×500px, `radius.lg` |
| Name | "Lily smith" — `typography.caption.large` |
| Role | "Owner" — `typography.heading.h4`, muted color |

### ImageGrid (3-up)
About page (`1:510`). Three equal columns, 400px height, 20px gap, `radius.lg`.

### ImageBreaker
Full-width featured image on About (`1:515`). 400px height, optional `overlay.imageScrim`.

---

## Gallery

### Product
| Property | Value |
|----------|-------|
| Figma symbol | `Product` (`1:1054`) |
| Min width | 320px |
| Height | ~358px |
| Gap (name to image) | 15px |

**Structure:**
- **Product information:** Name (`typography.caption.large`) + Price (`typography.heading.h4`, muted), inline with 6px gap
- **Image:** Flex-grow, `radius.lg`, object-cover

**Catalog (Seasonal Arrangements):**

| Name | Price |
|------|-------|
| Dawn Bloom | $55/Bunch |
| Solstice Stems | $30/Bunch |
| Whisper GreenS | $120/Bunch |
| Clarity PetalS | $55/Bunch |
| River Stone | $30/Bunch |
| Moonlit Meadow | $120/Bunch |
| Ember Leaf | $55/Bunch |
| Skyline Bloom | $75/Bunch |
| Still Waters | $250/Bunch |

### ProductGrid
3-column wrap layout (desktop). Gap: 60px row, 20px column. Section label "SEASONAL ARRANGEMENTS" in left column.

### ServiceModule
Gallery services section (`1:699`–`1:713`). Two-column row: text (max 500px) + image (50/50 split), top border divider, 30px vertical padding.

---

## Primitives

### Divider
Horizontal rule — `color.border.divider`, used between sections and service items.

### Logo
Brand text "Our Blooms®" with optional background image (`Logo Image` frame). Display font, registered trademark symbol.

---

## Component inventory summary

| Component | Type | Reusable | Figma node |
|-----------|------|----------|------------|
| Nav | Layout | Yes | `1:1136` |
| Nav Mobile | Layout | Yes | `1:1123` |
| Footer | Layout | Yes | shared |
| Button | Interactive | Yes | `1:1048` |
| Product | Content | Yes | `1:1054` |
| PromoSticker | Content | Home only | `1:58` |
| SectionHeader | Content | Yes | — |
| ContentBlock | Content | Yes | — |
| ServiceListItem | Content | Yes | — |
| ImageCarousel | Content | Home only | `1:70` |
| HeroImage | Content | Yes | — |
| AuthorProfile | Content | About only | `1:504` |
| ImageGrid | Content | About only | `1:510` |
| ImageBreaker | Content | About only | `1:515` |
| ProductGrid | Content | Gallery only | `1:650` |
| ServiceModule | Content | Gallery only | `1:699` |
| Divider | Primitive | Yes | — |
