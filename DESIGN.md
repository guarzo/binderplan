---
name: Pokémon Art Collection
description: A quiet exhibition of a personal card collection
colors:
  bg-deep: "oklch(0.16 0.018 285)"
  bg-primary: "oklch(0.19 0.02 285)"
  bg-raised: "oklch(0.235 0.022 285)"
  bg-hair: "oklch(0.30 0.02 285)"
  text-primary: "oklch(0.93 0.012 285)"
  text-muted: "oklch(0.70 0.02 285)"
  text-faint: "oklch(0.56 0.02 285)"
  accent: "oklch(0.78 0.13 300)"
  accent-soft: "oklch(0.70 0.09 300)"
  foil-violet: "oklch(0.72 0.15 300)"
  foil-cyan: "oklch(0.80 0.11 210)"
  foil-rose: "oklch(0.78 0.13 20)"
  border: "oklch(0.30 0.02 285)"
  border-faint: "oklch(0.26 0.018 285)"
  room-wall: "oklch(0.245 0.018 300)"
  room-warmth: "oklch(0.57 0.043 62)"
  room-wood: "oklch(0.34 0.035 58)"
  room-paper: "oklch(0.86 0.025 80)"
typography:
  display:
    fontFamily: "DM Serif Display, serif"
    fontSize: "clamp(2.6rem, 6vw, 4.4rem)"
    fontWeight: 400
    lineHeight: 1.12
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Source Sans 3, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.7
  label:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "0.72rem"
    fontWeight: 500
    letterSpacing: "0.22em"
spacing:
  binder-pocket-gap: "clamp(0.45rem, 1.2vw, 0.85rem)"
  binder-leaf-pad: "clamp(0.85rem, 2vw, 1.35rem)"
rounded:
  shelf-spine: "0.2rem"
  trade-image: "0.4rem"
  binder-arrow: "999px"
components:
  directory-entry:
    textColor: "{colors.text-primary}"
    padding: "1rem 0"
    typography: "{typography.body}"
  binder-arrow:
    backgroundColor: "oklch(0.93 0.018 285 / 0.96)"
    textColor: "oklch(0.16 0.035 285)"
    rounded: "{rounded.binder-arrow}"
    width: "2.75rem"
    height: "2.75rem"
  slab-trigger:
    backgroundColor: "oklch(0.205 0.018 285)"
    textColor: "{colors.text-primary}"
    padding: "clamp(0.75rem, 2vw, 1.5rem)"
  trade-evidence:
    textColor: "{colors.text-muted}"
  gallery-placard:
    textColor: "{colors.text-faint}"
    typography: "{typography.label}"
---

# Design System: Pokémon Art Collection

## 1. Overview

**Creative North Star: "A quiet exhibition under lamplight"**

The site is a personal, low-glare place to linger with art. The homepage frames actual collection cards on a dim wall and places volumes and collections on tactile shelves; the directory is a quieter finding aid. Both paths lead toward the artwork, never a dashboard of metrics. The published site and `PRODUCT.md` are the authority if this descriptive document drifts.

**Key Characteristics:** image-first; warm but restrained; navigable like a book; visibly distinct treatment for photographed slabs versus reconstructed binder leaves; factual provenance and physical uncertainty available without pretending a catalogue image is an in-hand check.

The main layout is not an identical grid of cards. Homepage frames, a two-shelf bookcase, directory rows, two-leaf desktop spreads, single-leaf mobile pages, and whole-slab viewing have different purposes. Trainer Full Arts follows the owner’s pocket-order scans. Do not force slabs into pockets or fabricate physical locations for top-loaded Trade cards. The Pikachu 30th Anniversary and Empoleon binders follow private owner-page evidence in their 2×2 physical order; that evidence is described in the repository without publishing the private photos.

## 2. Colors

The code's canonical palette is **OKLCH** (`layouts/partials/head.html`, `assets/css/site-foundation.css`). The frontmatter uses those real values instead of approximate sRGB hex; a Stitch-only hex linter may warn, but the running CSS must remain the source of truth.

### Primary and neutral

- **Indigo-tinted ink:** `--bg-deep`, `--bg-primary`, `--bg-raised` build low-glare depth. `--bg-hair`, `--border`, and `--border-faint` divide without forming nested cards.
- **Gallery light:** `--text-primary` carries important prose; `--text-muted` handles secondary content. `--text-faint` is reserved for short labels and low-priority details, not primary instructions.
- **One luminous thread:** `--accent` marks links. `--foil-violet`, `--foil-cyan`, and `--foil-rose` provide sparse shimmer for focus, hover, and occasional rules; they are not a background for every component.
- **Lamplit physical details:** `--room-wall`, `--room-warmth`, `--room-wood`, and `--room-paper` belong to the homepage wall, shelves and watchlist, not the default inner page.

**The Artwork Leads Rule.** Keep color on navigation and framing subordinate to actual local card and slab images. Do not use the foil sweep as gradient text.

## 3. Typography

**Display:** `DM Serif Display` (serif fallback), regular weight. Existing `h1` uses `clamp(2.6rem, 6vw, 4.4rem)` at `1.12` line-height; gallery headers narrow this at mobile widths. The type evokes printed exhibition titles, not a price catalogue.

**Body:** `Source Sans 3` (system sans fallback) at `1rem`, `1.7` line-height. Long-form measures are capped by `--content-width: 680px` or around 65–70 characters. Directory titles use the serif; captions and controls stay in readable sans.

**Placard / eyebrow:** Source Sans 3, `0.72rem`, weight 500, `0.22em` letter-spacing, uppercase. This is for short labels only, never paragraphs. Reserve `--text-faint` for large enough, nonessential text.

**Printed names:** render Japanese in `--font-cjk-jp` (Noto Sans JP and platform fallbacks), Chinese in `--font-cjk-sc` (Noto Sans SC and platform fallbacks), with appropriate `lang`. Keep the English identity and the original printed script together where the card calls for it; do not force an English display face onto CJK glyphs. Fonts load via Google Fonts with system fallbacks (`layouts/partials/head.html`).

## 4. Elevation

Depth comes from dark tonal surfaces, lightly outlined page material, the physical shelf and frame, and the photographs themselves. Static controls generally do not float; the homepage frames and shelf spines use shadows to suggest physical objects. The slab wall shows the full case without decorative glare, and the binder holds pages rather than cards-on-cards.

### Shadow vocabulary

- **Framed card mat:** `0 1rem 1.6rem oklch(0.08 0.01 285 / 0.45)` in `assets/css/site-foundation.css`, only for the homepage art wall.
- **Binder side arrow:** `0 0.85rem 1.8rem -1.2rem oklch(0.04 0.02 285 / 0.95)` in `assets/css/binder.css`, to keep navigation clear beside a spread.
- **Slab photography:** no CSS shadow on the photograph in the dedicated slab gallery; the real photographed object is the material.

## 5. Components

### Navigation

The header is opaque ink, not default glass. Links have a readable hover, active state, and a 2.75rem mobile minimum height. The directory uses typographic rows with descriptions and an outbound arrow; shelf spines are the homepage's more tactile route map. Keyboard focus has a 3px `--foil-cyan` outline with offset. The skip link appears on focus.

### Home bookcase

The homepage continues the warm room into one bookcase with binders above and slab collections below. Volume I and Touchstones are fixed face-out covers chosen in `data/exhibition.yaml`; the remaining binders read as distinct spines, and slab collections read as stacks with no more than ten drawn cases and their true count on the paper tag. Holding carries Trade as a separate ribbon-tab link, never as another book. On phones each shelf remains upright and scrolls sideways with scroll snap, a visible swipe hint, keyboard focus, and the same destinations.

### Binder leaves and controls

Volume I and II fold opening and chapter transition leaves into the page header and first-leaf chapter tabs while retaining their physical IDs and sequence in the source. Desktop shows paired presented leaves sized to the viewport height; the gutter rings and arrows recede around the art, and a visible chapter/spread line sits below. Mobile shows one full-width leaf, moves the arrows below it, lets the site header scroll away, and supports a horizontal swipe without changing keyboard or arrow navigation. Stamped Cards opens on its photographed sequence, with later explanatory copy preserved below the binder. Pocket grids reflect their manifest geometry (3×3 or Emolga 2×2). The inspector is a centred, full-focus temporary view with a collection position line, Close / Previous / Enlarge / Next, and focus restoration on Escape. Card facts stay visible, while source attribution and review notes sit in a sentence-based disclosure. Fit and enlarge modes never display an image larger than its served intrinsic dimensions. Printing uncertainty uses a small corner ring and one plain-text legend; full wording remains in the button’s accessible name and inspector source record without changing the claim.

### Holding Trade evidence

The five top-loaded cards are a digital grouping after photographed pages, not a new physical spread. Their availability is explicit and limited to those five. Each card's image evidence can be expanded inline, including the archived photograph, provider record where used, and review note. Do not imply a price, sale, or ownership transfer.

### Slab exhibition

Slab photographs use a dedicated two-column desktop wall and one-column mobile wall. Each full object opens an independent dialog with previous/next, an enlarge control, source photograph, keyboard support and a fallback description. The wanted Masaki references stay distinguishable from owned objects. Never replace the whole graded object with an unlabelled bare card scan.

### States and motion

Use `--ease-out-expo` and `--ease-out-quart` for small hover/position feedback, not bouncing or layout-property animation. Bookcase hover movement is transform-only and returns to the resting pose under `prefers-reduced-motion`. Controls have default, hover, focus, disabled and missing-image treatments where applicable. Local reviewed media is required; no visitor-side third-party card-image fetches.

## 6. Do's and Don'ts

### Do:

- **Do** let the cards and whole slabs set the visual mood while chrome recedes.
- **Do** use manifest-backed physical order and distinguish owner-directed digital sequences from observed pocket placements in data and inspector.
- **Do** keep controls operable by keyboard and touch; check dark-background WCAG AA text contrast and multilingual glyphs at desktop and mobile widths.
- **Do** treat `PRODUCT.md` as the strategic brief, this file as a scan of real CSS, and `AGENTS.md` as the evidence and implementation rules.

### Don't:

- **Don't** use generic SaaS / dashboard chrome: dark-blue uniform cards or a sticky app header.
- **Don't** turn the site into TCG marketplaces (TCGPlayer, eBay): price tags, condition badges, buy buttons or listing-grid clutter. A handful of Trade cards does not change that rule.
- **Don't** mimic crypto / NFT galleries with neon-on-black, glossy 3D or hype energy.
- **Don't** make a corporate-minimal startup landing page: sterile white or stock-photo cleanliness.
- **Don't** use gradient text, glassmorphism as a default, invented grades, owner status inferred from a reference print, or catalogue matches presented as in-hand identity checks.
