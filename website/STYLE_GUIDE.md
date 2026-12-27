# Castward Style Guide — Coastal Field Atlas

Castward looks like a coastal field atlas and a marine chart: sharp, rugged, editorial and easy to read. This guide is the contract for every template on `castward.app`.

## Where the style lives

| Layer | File | Role |
|---|---|---|
| Fonts | `public/assets/fonts/fonts.css` + `*.woff2` | Self-hosted Latin subsets. No third-party font requests. |
| Base | `public/assets/style.css`, `design.css` | Legacy structure. Do not add new rules here. |
| Theme | `public/assets/theme.css` | The design system. It loads last. It wins. |
| Page add-ons | `guide-rich.css`, `tide-stations.css`, `atlas*.css`, `search.css`, `conditions.css` … | Tool-specific chrome. Use tokens from `theme.css`. |
| Shell | `scripts/build.py` (`render_page`) | Emits `<head>`, header, footer. Font preloads live here. |

Build: `VERCEL_ENV=preview python3 scripts/build_vercel.py`. Edit sources only. Never edit `dist/` by hand.

## Design tokens

Defined in `:root` of `theme.css`. Use the token, never a raw hex.

| Token | Value | Use |
|---|---|---|
| `--parchment` / `--paper` | `#F7F5EF` | Page canvas |
| `--chart-white` / `--surface` | `#FFFFFF` | Cards, tables, panels |
| `--fog` / `--surface-alt` | `#ECE9E0` | Callouts, striped rows, drawers |
| `--hairline` / `--line` | `#DDD8CA` | 1px rules and card borders (decoration only) |
| `--navy` / `--ink` | `#0B253A` | Primary ink, header, hero, table head |
| `--slate` / `--muted` | `#475569` | Secondary ink |
| `--kelp` / `--teal` | `#0F766E` | Species and water badges, active tabs, focus ring |
| `--buoy` / `--coral` | `#C2410C` | Primary CTA fill. Use sparingly. |
| `--buoy-hover` | `#9A3412` | CTA hover |
| `--coral-bright` | `#D95D39` | Decoration only (rules, dots, chart marks). Never text. Never a button fill with white text. |

### Surface hierarchy

1. Parchment canvas (page).
2. Chart-white cards and tables (raised by a hairline, not by heavy shadow).
3. Fog wells (callouts, notes, nested panels).
4. Navy surfaces (header, hero, table head, footer). Text on navy is `#FFFEF9`.

### WCAG AA contrast checks

Measured with the WCAG 2.x relative-luminance formula.

| Pair | Ratio | Result |
|---|---|---|
| Navy `#0B253A` on parchment `#F7F5EF` | 14.38:1 | AAA |
| White on navy | 15.67:1 | AAA |
| Slate `#475569` on parchment | 6.95:1 | AA |
| Slate on white | 7.58:1 | AA |
| Slate on fog `#ECE9E0` | 6.24:1 | AA |
| Kelp `#0F766E` on white | 5.47:1 | AA |
| Kelp on parchment | 5.02:1 | AA |
| White on buoy `#C2410C` | 5.18:1 | AA (CTA text) |
| White on buoy hover `#9A3412` | 7.3:1 | AAA |
| Buoy `#C2410C` on parchment | 4.75:1 | AA (text links) |
| White on `#D95D39` | 3.77:1 | **Fail** — banned for text and CTA fills |
| Hairline `#DDD8CA` on parchment | 1.31:1 | Decoration only |

Rule: any new text or button colour pair must reach 4.5:1 (3:1 for text of 24px or larger).

## Typography

| Role | Family | Use |
|---|---|---|
| Display | `Fraunces` (500–700, italic 500/600) | H1, H2, hero, card titles |
| Body and UI | `Plus Jakarta Sans` (400–800) | Prose, navigation, buttons, forms |
| Data | `JetBrains Mono` (400–700) | Water temp °F, depth ft, line lb-test, lure oz, tide height, GPS, fees, dates in tables |

- Tokens: `--display`, `--font` / `--font-body`, `--font-mono`.
- All data uses `font-variant-numeric: tabular-nums` so columns align.
- Fluid scale: `--text-hero`, `--text-h1`, `--text-h2`, `--text-h3`, `--text-lead`, `--text-body` (1.02rem), `--text-sm`, `--text-xs`.
- Sentence case. No all-caps headings. Table heads use small caps-style uppercase at `0.74rem` with `0.08em` tracking.
- Fonts are self-hosted with `font-display: swap`. The build preloads Fraunces 500–700 and Plus Jakarta Sans 400 and 600.
- To add a font weight: put the `.woff2` in `public/assets/fonts/`, add an `@font-face` in `fonts.css`, and keep the file Latin-subset.

## Prose and layout

- Running prose measure: `65–72ch` (`--measure: 70ch`, applied to `p, li, dd, blockquote` in `main`).
- Content wrap: `.wrap` is `min(1280px, 100% − 96px)` at 1440px and `100% − 32px` at 390px.
- Vertical rhythm: sections use 96px padding at desktop and 38px at 390px.
- Do not change `<title>`, `<h1>`, canonicals, JSON-LD or internal links when you restyle. This is an SEO rule.

## Field cards

Applies to `.trip-card`, `.species-card`, `.guide-card`, `.country-card`, `.region-card`, `.habitat-card`.

- Chart-white fill, 1px hairline border, 10–14px radius.
- Photo on top with fixed aspect ratio. Title in Fraunces. Meta line in Slate.
- Badges: Kelp fill for species and water. Fog fill for neutral tags.
- Hover: border turns Kelp and `--shadow-md` appears. No movement larger than 2px.
- Card links keep their anchors. Do not remove links from cards.

## Data tables (tide, depth, lure, licence, comparison)

- Wrapper (`.guide-table`, `.field-table-scroll`, `.gr-table-wrap`, `.legal-table-wrap`, `.month-scroll`) scrolls on the X axis. The page never scrolls sideways.
- Wrapper: chart-white, hairline border, 10px radius, `tabindex="0"`, `role="region"` and an `aria-label`.
- Table inside a wrapper has `min-width: 560px` (520px at 390px) so columns stay readable and scroll.
- Head: navy fill, white text, `0.74rem` uppercase. Row heads (`th[scope=row]`) are bold ink.
- Body: 13px/16px padding, hairline row rules, striped rows `#F9F8F2`.
- Numeric cells use JetBrains Mono with tabular numerals.
- Show the hint "Scroll the table to compare all columns." below 900px.
- Every table needs a source and a checked date nearby when it shows fees, tides or regulations.

## Interactive atlas and tool chrome

- Map, atlas, calculators, tide charts, calendar and search keep their own scripts and markup. Do not restyle them in a way that hides controls.
- Tool panels: chart-white card, hairline border, navy header strip, Kelp active tab, controls at 44px minimum height (48px at 390px).
- Result values: JetBrains Mono, large, tabular.
- Focus ring: 3px Kelp outline with 3px offset on every interactive element.
- Do not touch the Cast & Catch game (`.game-shell`) or the Plan with Castward chat (`.chat-launch`, `#castward-chat`).

## Buttons and CTAs

- Primary CTA: Buoy `#C2410C` fill, white text, 48px minimum height, hover `#9A3412`.
- Secondary: chart-white fill, navy text, Slate-strong border.
- Use one primary CTA per view. Use navy buttons for neutral actions.
- Sponsored links keep `rel="sponsored nofollow noopener noreferrer"`.

## Gear recommendation cards

- Amazon Associates tag `mediaatlas08-20`. The build adds the tag. Do not hand-write it.
- One "Check price" link per named product. No invented prices or specs.
- Card: chart-white, hairline border, product name in Fraunces, one-line reason in body text, spec values in JetBrains Mono.
- Do not place an affiliate disclosure on gear pages. The disclosure lives only on `/affiliate-disclosure/`.

## Header, search and navigation

- Header: parchment, 76px (68px below 900px), brand left, Tools menu, search, one Plan link.
- Below 900px the nav is a full-height drawer. Links use Fraunces at 1.5rem with 52px rows.
- Search (⌘K and `/search/`) uses the same card and focus rules. Its submit button uses Buoy.
- Footer: navy surface. All internal links stay.

## Responsive rules

### 390px (phone)

- `document.documentElement.scrollWidth` must equal the viewport width. Zero sideways scroll.
- `.wrap` is `100% − 32px`. Sections use 38px padding.
- H1 is `clamp(1.7rem, 7.2vw, 2.2rem)` on page intros.
- Media (`img`, `video`, `iframe`, `svg`, `canvas`) is `max-width: 100%`.
- Long tokens wrap (`overflow-wrap: break-word`).
- Tables scroll inside their wrapper.
- Touch targets are 44px or larger.

### 1440px (desktop)

- Content wrap 1280px max. Prose 65–72ch. Article pages may add a 320px aside.
- Tool and atlas pages may use the full wrap.

## Pass 2 component patterns (2026-12-27)

All Pass-2 rules sit in the last block of `theme.css`. They change presentation only.

### Field-spec box (`.field-spec`)

- Built by `field_spec_box()` in `scripts/species_glossary.py`. It sits directly under the H1 block on every `/species/*` page.
- It shows only values the catalogue records: water type, prime season, country records, linked waters, checked date.
- Never invent water temp, depth, line test or lure weight. Add a row only when the catalogue holds a cited value.
- Look: chart-white `<dl>`, hairline border, 3px Kelp top rule, small uppercase labels, JetBrains Mono tabular numbers (`.spec-val`).
- Phone: 2 columns, spec box above the photo. Desktop: box left, photo floats right.

### Species and tide matrices

- Wrappers `.field-table-scroll` and `.guide-table` scroll on X. The first column is sticky with a hairline edge and an opaque fill.
- Head is navy. Caption is a fog strip with the source and checked date.
- `app.js` adds a "Copy table" (tab-separated) and "Print table" toolbar above any wrapper with 4 or more rows. Buttons are 44px high.
- Print mode isolates the chosen table with `body.cw-print-one` and `.cw-print-target`.

### Atlas controls

- `.atlas-filters` is a chart-white panel with a 3px navy top rule.
- Filter pills (`.atlas-water button`, action row) are 44px (48px at 390px). Active pill is navy with `#FFFEF9` text.
- Submit button uses Buoy. Result count uses JetBrains Mono.

### Direct-answer verdict callout

- `.mx-answer`, `.geo-answer-box`, `.lic-answer`: Kelp-tint fill, 5px Kelp left rule, navy text, 70ch measure.

### Gear cards (`.shop-item`)

- Chart-white card, Fraunces product name, Slate reason line, one Buoy "Check price" button (44px, full width at 390px).
- Keep tag `mediaatlas08-20` and `rel="sponsored nofollow noopener noreferrer"`. No disclosure on these pages.

### Header, search and footer

- Header is sticky with a hairline rule. Search pill, menu button and nav links are 44px or larger. Drawer rows are 52px.
- Search hits are 64px rows. Arrow keys move focus. The active hit has a 3px Kelp ring.
- Footer is navy. Footer links are 44px high. Column heads use JetBrains Mono caps in light teal.

## Pass 3 component patterns (2026-12-27)

All Pass-3 rules sit in the last blocks of `theme.css`. They change presentation only. Titles, H1s, slugs, canonicals and JSON-LD stay unchanged.

### Tools workbench (`.fw-box`, `.fk-box`, `.bs-box`, `.cal-tool`)

- Panel: chart-white, hairline border, 3px navy top rule, 12px radius, Fraunces H2.
- Field labels: JetBrains Mono, 0.72rem uppercase. Grid aligns inputs to the bottom edge so wrapped labels do not stagger the row.
- Inputs and selects: 48px high, 1.5px strong border, mono tabular numerals for numbers, 3px Kelp focus ring.
- Result (`.fw-out`): parchment well, 5px Kelp left rule, mono result value.
- Actions (`.fw-actions`): 48px buttons, outline navy. Full width at 390px. Print buttons print the result only.

### Trip, video and glossary cards

- `.reel-card`, `.short-tile`, `.short-fact`, `.trip-card`, `.guide-card`: chart-white, hairline border, 12px radius, Kelp border on hover, Fraunces titles, body text in Plus Jakarta Sans (never mono for sentences).
- Glossary: hairline rule above each term, Fraunces term, A–Z jump buttons are 44px.

### 44px target rules

- Standalone links in lists, link rows (`a.link`), FAQ and source `summary`, tide station list links, table-toolbar buttons, gear "Check price" links, footer privacy link and map zoom buttons are 44px or taller.
- Links inside running prose are exempt (WCAG 2.5.8).

### Print field sheet (`@media print`)

- Hides header, footer, nav, search, dialogs, cookie banner, atlas map chrome, gear cards, video, filters and buttons.
- Keeps H1, the field-spec box, answer callouts and every table. Tables lose sticky columns and scroll wrappers, get 0.5pt borders, repeat the head row on each page and never split a row.
- Ink is black on white. Images print grayscale at 60% width. External links print their URL.
- A one-line footer reminds readers to verify regulations with the agency.
- "Print table" (`body.cw-print-one`) still prints only the chosen table.

## Pass 4 component patterns (2026-12-27)

All Pass-4 rules sit in the last block of `theme.css`. They change presentation and add in-page links only. Titles, H1s, slugs, canonicals and JSON-LD stay unchanged.

### Quick-Jump strip (`nav.cw-jump`)

- Species: built in `scripts/species_glossary.py` (Where to fish, Local names, Seasons, Rules, Compare). It sits under the field-spec box and photo.
- Guides and trips: built by `scripts/jump_strip.py`, called from `build.py` after the affiliate step. It links only to ids that exist on the page, in page order: Overview, Waters, Species, Seasons, Steps, Gear, Rules, FAQ. It needs 3 or more targets.
- The same module adds `id="gear"` to the first `.cw-gear-recs` section so the Gear pill has a target.
- Look: "Jump to" label in JetBrains Mono, then 44px pills (chart-white, strong hairline, navy text). One row, scrolls on X below 900px with a right fade. Wraps at 900px and above. Hover and focus fill navy.
- Selector is `nav.cw-jump.cw-jump a` on purpose. It must beat `.field-detail a:not(.btn)`.
- The strip is not sticky. Trip pages already have a sticky FIELD NOTES bar.
- Never add a pill for a section the page does not have. Species pages have no gear section, so they have no Gear pill.

### Gear cards (`.shop-item`)

- 12px radius, 4px Kelp left edge, Fraunces name, Slate reason, one Buoy "Check price" button (44px, full width at 390px, left aligned on desktop).
- Trip shopping lists use a row layout from 700px: name and reason left, button right.
- Tag `mediaatlas08-20`, `rel="sponsored nofollow noopener noreferrer"` and `data-outbound` stay. No disclosure on these pages.

### Shorts companion cards

- `.short-cover` (hub): navy frame, 9:16 cover, Kelp play badge with a JetBrains Mono duration. Centered at max 260px at 390px.
- `.page-short-body iframe` (guides and species): navy frame, `aspect-ratio: 9 / 16`, max width 340px. The max-width uses `!important` because the embed has an inline `max-width:100%`.
- `.reel-card video`: 4px navy ring. Captions use Plus Jakarta Sans. Fraunces for titles.
- Aspect ratios are fixed in CSS, so the embed causes no layout shift.

### Trip summary tiles (`.trip-summary`)

- Built by `trip_tiles()` in `scripts/jump_strip.py` from the trip record: water, access, method, habitat, target fish count, checked date. A tile shows only when the record holds the value.
- Look: chart-white `<dl>`, 3px Kelp top rule, small uppercase mono labels, JetBrains Mono tabular values. 2 columns at 390px.
- Preparation briefs show no target-fish tile, because their species are not verified.

### Near-me wizard

- Options are 56px minimum with a strong hairline and a Kelp hover. The primary button is Buoy. Result cards have a Kelp top rule.

## Pass 5 component patterns (2026-12-27)

All Pass-5 rules sit in the last blocks of `theme.css`. Titles, H1s, slugs, canonicals, JSON-LD, sitemap, robots and affiliate attributes stay unchanged.

### Field Card Action Bar (`.cw-actionbar`)

- Built by `action_bar()` in `scripts/jump_strip.py`. `install()` adds it to every guide and trip page, after the Quick-Jump strip.
- Two buttons: "Copy field summary" (secondary pill) and "Print field card" (navy pill). Both are 44px tall. At 390px they share one row, 50% each.
- Handlers live in `public/assets/app.js`. Copy reads the page DOM only: H1, URL, trip tiles or field-spec values, direct answer, section names, and a verify-regulations line. It invents no text. A `role="status"` span reports "Copied".
- Focus ring: 3px Kelp, 3px offset. Hover: Kelp border. The bar is hidden in print.

### Print Field Reference Card (`@media print`)

- Applies to species, guide and trip pages. Black on white, A4 with 14mm margins.
- Hidden: header, footer, nav, Quick-Jump, action bar, video and Shorts, gear cards, search.
- Shown: H1, field-spec and trip tiles as a 3-column bordered grid with JetBrains Mono tabular values, season and rules sections (kept together), and all tables with 0.5pt borders and a repeated head row.
- Footer line: "castward.app - Castward field card - verify regulations with the official agency before you fish."

### Table Scroll Affordance

- `.field-table-scroll`, `.guide-table`, `.gr-table-wrap`, `.legal-table-wrap` and `.month-scroll` use a layered background: white "cover" gradients with `local` attachment over navy edge shadows with `scroll` attachment. A shadow shows only on the side where content is clipped. No JavaScript.
- Cells use `font-variant-numeric: tabular-nums`. Wrappers take `max-width: 100%`, so nothing clips at 390px.

### Audit rules

- Shared focus ring on `main` links, buttons, summaries and inputs: 3px Kelp, 3px offset.
- Extra 44px rules: list-row links, `h3 > a`, `.evidence-link`, `.conditions-controls` and `.style-classics` links, `.panel > a`, citation superscripts (44px hit area, negative margin keeps the line height) and the footer cookie button.
- Audit pages: `/`, `/species/`, a species page, `/guides/`, a guide, `/trips/`, a trip, `/videos/`, `/near-me/`. Result: 0px overflow and 0 controls under 44px at 390px and 1440px. Links inside running prose are exempt.

## Verification checklist (run before each release)

1. `VERCEL_ENV=preview python3 scripts/build_vercel.py`
2. `python3 tests/static_test.py` (H1s, descriptions, internal links, no inline disclosures)
3. `node --test tests/engine.test.cjs tests/world-engine.test.cjs`
4. `python3 -m http.server 3116 --directory dist`, then check at 390px and 1440px: home, atlas, a species page, a guide, a trip, a tide station, a licence page, a tool, search. Confirm no sideways scroll, correct fonts (`document.fonts`), no external font hosts.
5. Stop the server.

## Known baseline test notes (2026-12-27)

- `tests/vercel_test.py::test_redirects_unique_and_not_loops` expects 519 redirects. The file has 538. This predates the style work.
- `tests/release_test.py` fails a retained-profile count assertion. This predates the style work.
