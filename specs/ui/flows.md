# User Flows — Sweet Flower Shop (Our Blooms®)

Source: [Figma — sweet-flower](https://www.figma.com/design/HWEQuCe3AdGJHbbb5xH8w2/sweet-flower)

---

## Site map

```
/ (Home)
├── /gallery
├── /about
└── Contact (external: mailto / contact link)
```

Three primary pages plus contact action. No cart, checkout, or auth flows in current design.

---

## Primary navigation flow

```mermaid
flowchart LR
  Home["/ Home"]
  Gallery["/gallery"]
  About["/about"]
  Contact["Contact (mailto)"]

  Home -->|Nav: Gallery| Gallery
  Home -->|Nav: About| About
  Home -->|Nav: Contact| Contact
  Gallery -->|Nav| Home
  Gallery -->|Nav| About
  About -->|Nav| Home
  About -->|Nav| Gallery
```

**Nav links (all screens):**
| Label | Target |
|-------|--------|
| Gallery | `/gallery` |
| About | `/about` |
| Contact | `mailto:hello@figma.com` (replace with production email) |

**Mobile:** Same destinations via hamburger menu overlay (`Nav Mobile` open state).

---

## Home page flows

### Flow H1: Learn about the brand
```
Home → "ABOUT US" button (Who We Are section) → /about
Home → "ABOUT US" button (Work With Us section) → /about
```

### Flow H2: Browse arrangements
```
Home → Nav "Gallery" → /gallery
Home → Image carousel (decorative — no link in Figma) → no navigation
```

### Flow H3: Contact
```
Home → Nav "Contact" → mailto
Home → Footer "Contact" → external link (placeholder in Figma)
```

### Flow H4: Promo awareness
```
Home → View hero + promo sticker ("10% Off Your First Order")
```
*No CTA on sticker in design — informational only.*

---

## About page flows

### Flow A1: Book consultation
```
/about → "BOOK A CONSULTATION" button → external booking (placeholder: figma.com/sites in design)
```
**Spec note:** Replace placeholder href with real booking URL or contact form route when product spec defines it.

### Flow A2: Return to catalog
```
/about → Nav "Gallery" → /gallery
```

### Flow A3: Contact from footer
```
/about → Footer "Contact" → external link
```

---

## Gallery page flows

### Flow G1: View product catalog
```
/gallery → Browse Seasonal Arrangements grid (9 products)
```
*Products display name + price. No product detail page or add-to-cart in Figma.*

### Flow G2: Learn about services
```
/gallery → Scroll to Services section → Read 3 service modules
```
*Informational — no inline CTA per service row.*

### Flow G3: CTA to About
```
/gallery → "Work with us" section → "ABOUT US" button → /about
```

### Flow G4: Cross-navigation
```
/gallery → Nav → Home | About | Contact
```

---

## Cross-page CTA matrix

| CTA label | Source screen | Destination |
|-----------|---------------|-------------|
| ABOUT US | Home (×2), Gallery | `/about` |
| BOOK A CONSULTATION | About | External booking (TBD) |
| Gallery (nav) | All | `/gallery` |
| About (nav) | All | `/about` |
| Contact (nav/footer) | All | mailto / external |

---

## Responsive flows

All flows are identical across breakpoints. Layout adapts; navigation pattern changes:

| Breakpoint | Navigation pattern |
|------------|-------------------|
| Desktop (≥1280) | Horizontal nav bar, all links visible |
| Tablet (800) | Horizontal nav bar, reduced padding |
| Mobile (375) | Hamburger → overlay menu |

**Mobile menu flow:**
```
Any page → Tap hamburger → Menu opens (State=Open)
Menu open → Tap link → Navigate + close menu
Menu open → Tap close icon → Menu closes (State=Closed)
```

---

## Out of scope (not in Figma)

The following flows are **not** defined in the current design and require product spec before implementation:

- Product detail pages
- Shopping cart / checkout
- User authentication
- Search or filtering
- Newsletter signup
- Promo code redemption ("10% Off" has no redemption flow)

When adding these flows, update this spec and Figma first per `AGENTS.md`.
