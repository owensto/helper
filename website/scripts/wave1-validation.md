# Wave-1 trip comparison and tackle preparation

Date: 2026-12-31. Branch: `castward-launch`.

## Delivered

- Two date cards on the existing calendar page. Each card has moon phase and estimated illumination, a place, a tide station/time zone, Tide/Wind/Access notes and checks, and species/licence links.
- Local browser storage, calendar-day import, missing-data messages, clipboard fallback, and a two-column print brief. The copied brief uses tab-separated columns.
- A line-failure checklist on the knot page and in the shared trip checklist.
- A measured spool-clearance calculator on the spool page and in the shared trip checklist. The default target is 2 mm. A user can enter the reel-specific target.
- Four task-matched Amazon links in each tool. The existing beacon owns outbound events. The shared checklist is visible below the game instructions on `/play/`.

## Route and content checks

- Baseline: **3,031 routes**. Final build: **3,031 routes**. Added: **0**. Removed: **0**.
- The first before/after builds used the same default origin setting. All 3,031 titles and H1s matched exactly.
- The final build used `SITE_URL=https://castward.app AMAZON_ASSOCIATE_TAG=mediaatlas08-20 npm run build`.
- All titles still match. The five named protected pages retain their H1s and slugs. The only H1 difference from the preview baseline is the directory's generated item count: 1,133 versus 1,335 with a production origin. This change comes from the existing origin-dependent directory filter.
- All **10,103** Amazon anchors in the final HTML have the required tag and exact `rel` value. Client-rendered links also pass the unit and browser checks.
- No competitor credit, price, rating, or inline affiliate disclosure was added.
- The global zero-competitor-reference gate is **not met**. Three existing trip pages still contain commercial source links: `/trips/g-malta-gozo-offshore/`, `/trips/g-netherlands-sneekermeer-friesland/`, and `/trips/g-philippines-subic-bay-offshore/`. The existing marine timeline also refers to a nonprofit from the supplied comparison report. These references predate this change. No source substitution was made without evidence.

## Tests

- Full production-origin build: **passed**.
- `npm test`: **26/26 passed**.
- New unit tests: **4/4 passed**, also checked in Pacific/Kiritimati and America/Los_Angeles.
- New browser suite: **80 checks passed**. It covers desktop/mobile cards, persistence, year rollover, missing moon data, invalidated checks, blocked storage, clipboard fallback, two-column print CSS, all three diagnoses, clearance boundaries, shared lists, and one beacon event per clicked Amazon link. External requests were intercepted locally.
- `npm run check`, new JavaScript syntax checks, Python compilation, and `git diff --check`: **passed**.
- Static audit: **3,031 routes passed** for H1 count, descriptions, local links, and disclosure placement.
- Expanded Node suite (`node --test tests/*.test.cjs scripts/tackle_prep.test.cjs`): **127/131 passed**. Four failures remain in the existing rich-guide and trip-type tests. They expect older article content, dates, or page structures.
- Expanded Python suite: **12/25 test files passed**. The compatibility browser entry point duplicates the world-browser test and was not run twice. Tests affected by the production-origin setting were repeated after the final build.
- `npm run audit` passes its static stage, then fails the existing release test, which expects 798 profiles.

Remaining Python failures: `atlas_test.py`, `conditions-build_test.py`, `continental_browser_test.py`, `global_browser_test.py`, `guides_test.py`, `index_policy_test.py`, `preview-images.test.py`, `release_test.py`, `species_glossary_test.py`, `trip-images.test.py`, `vercel_test.py`, and `videos_test.py`, plus `world_browser_test.py`. They cover older catalog counts, removed query links, guide/media expectations, an index-policy mismatch, and browser crashes in the large standalone-preview tests. The three legacy browser tests used the installed Chromium on macOS instead of their hard-coded Linux path.

The full repository suite is **not green**. Existing test expectations and source-credit cleanup require separate review. The new feature tests pass. Tests were not weakened to hide the failures.

## Changed files

- `scripts/build.py`
- `scripts/tackle_prep.py`
- `scripts/tackle_prep.test.cjs`
- `scripts/wave1_browser_test.py`
- `scripts/wave1-validation.md`
- `src/assets/tackle-prep.css`
- `src/assets/tackle-prep.js`
- `src/assets/trip-compare.js`
- `src/assets/trip-pack.css`
- `src/assets/trip-pack.js`

Only these source and script files belong in the local commit. Existing generated output, test-result changes, and unrelated untracked files remain outside it. No push or deployment was made.
