---
name: visual-review
description: Screenshot, measure and copy-audit an interface before anyone else sees it. Use after building or changing product UI, a prototype, a claude.ai or Cowork artifact, or any HTML page people will use, and when asked for a visual review, screenshot review or polish pass.
---

# Visual review

Code review, tests, and typecheck cannot see visual defects. Misalignments, inconsistent row heights, elements not reaching full width, clipping behind fixed bars, awkward text wrapping, unreviewed desktop screens, skipped pages—all pass green and look wrong. Most of these defects are obvious once a screenshot is in front of you; the failure mode is not capturing and looking, not inability to notice. The same holds for copy: the builder reads its own hint lines as helpful, and a fresh reader sees them as clutter.

This skill is the **review gate**: nothing interface-shaped reaches the user until it has passed. It is the review discipline (a matrix that guarantees coverage, a checklist applied to every capture, a coverage ledger, and a defect report a fix agent can act on), not a capture tool—capture mechanics live in `references/capture-recipes.md`. If you have design-guideline skills (layout, writing, interface polish, typography, colour, accessibility), read the one a defect falls under before proposing its fix.

## Before starting: check for updates

If `scripts/check-update.sh` exists in this skill's folder, run
`bash <this skill's folder>/scripts/check-update.sh` from the user's project
folder. It checks at most once a day and prints nothing when the skill is
current.

- **It reports an update:** run it with `--diff` and read the code changes.
  Show the user the release notes and a short summary of the changes, flagging
  anything the notes do not explain. Ask whether to update now, update now and
  automatically from now on, or not now. For the first run it with `--apply`;
  for the second run it with `--enable-auto`, then `--apply`; for the third
  carry on.
- **It reports an automatic update:** run it with `--diff` and read the
  changes. If they match the release notes and do nothing risky, run it with
  `--apply` and tell the user in one line. Otherwise show the user your
  concerns and ask.
- **After `--apply` succeeds:** re-read this SKILL.md before continuing.
- **It reports a migration conflict:** show the user the conflicting files
  and wait for them to choose which version to keep.

## Scope gate

Pick the tier, then run it before reporting the work as done:

- **Full matrix** (Steps 1–4): non-trivial changes to product UI in a real application, reusable components that affect product surfaces, and any surface the user explicitly asks to have reviewed.
- **Prototype pass** (below): every other interface people will use or test—prototypes, claude.ai and Cowork artifacts, internal tools, HTML pages with controls.
- **None**: deliberately rough grey-box wireframes. They are rough on purpose; hand them over unreviewed.
- **Smoke check**: slides, diagrams, explainers and planning documents. Open one view, confirm it renders without clipping or overflow, and hand it over.

A change to a shared component (a card, a list row, a header) means reviewing **every surface that renders it**, not just the screen that motivated the change. Implementation subagents that verified with tests or typecheck have not done this; green tests never close an interface.

## Fresh-context critic

Run the review in a subagent that sees only the page (URL or path), the brief and this skill—never the builder's reasoning. Ask it for the defect list in the Step 4 format. Fix every high and medium defect, re-run the critic once, then hand over with a one-line note of what the critic found and what remains. If you are the critic, do the review yourself rather than dispatching another.

## Prototype pass

1. **Capture** at 1280×900 and 400×800 (the Cowork and claude.ai side panel), each in the default state, hovering the main clickable item, and with the main disclosure, dialog or edit state open. A clickable item whose only hover response is the pointer cursor has no visible cue. Use `references/capture-recipes.md` §3 for static pages and artifacts.
2. **Sweep:** run the measurement sweep (§5) at both widths. Its `near-miss-edge`, `control-share` and `button-spans-line` checks need no selectors.
3. **Copy ledger:** apply checklist item 13 to every visible string, `placeholder`, `title` and `aria-label`, reading the HTML source as well as the screen.
4. **Look:** review each capture at native resolution against checklist items 1, 2, 4, 7, 13 and 14.
5. **Report** as Step 4, with the copy ledger in place of the coverage ledger: one row per string with keep, cut, cue or label and the test letter that decided it.

## Step 1: Scope, then build the review matrix

**Scope first — the full cross-product is the worst case, not the default.** Identify which axis the change actually affects and fan out on that one, holding the others at a single representative value. A title-wrapping tweak fans out on the 1-line/2-line **state** at one screen and one width—not at every breakpoint. A colour-token change fans out on **theme** (light/dark), where breakpoint is irrelevant. Only a change that plausibly moves all three axes—a global layout primitive, a shared token, top-level CSS—warrants the real cross-product. Scoping well turns O(screens × breakpoints × states) into roughly O(screens + breakpoints + states), usually a 5–10× cut with near-zero coverage loss because the dropped cells were redundant.

Then enumerate the scoped matrix across the three axes. Within that scoped plan, do not silently skip a cell because it "probably didn't change"—missed defects cluster precisely on the cells assumed unchanged: desktop screens never screenshotted, a detail page skipped entirely, a state variant never opened.

1. **Every affected screen — derived from the diff, not recalled.** Start from `git diff --name-only`. For each changed component, find where it renders: grep direct render sites (e.g. every `<EpisodeCard`), but also trace indirect composition—shared layout providers, slots, re-exports, route configs, and global CSS / design tokens the diff touched (a token or global-CSS change affects *every* screen). Cross-check the list against the app's route inventory (router file, sitemap). List any surface you deliberately exclude, with the reason.
2. **Every breakpoint the change renders at — test boundaries, not just representatives.** Minimum: **390px** (mobile) and **≥1280px** (desktop). For each CSS breakpoint the change crosses (e.g. `min-width: 768px`), capture **just below and at** it (767px *and* 768px)—failures live on the far side. Add one **short-viewport** height (e.g. 390×640) when fixed, sticky, or `vh`-based UI changed.
3. **Relevant states — each one actually reached and verified.** Empty vs populated; 1-line vs 2-line (or truncated) text in the same row/card; overlays open (mini player, bottom sheet, modal, dropdown); loading/skeleton; error; light and dark theme if the surface supports both. When a control changes its icon, label, loading indicator, width, or visible content, treat **every visible variant as a separate state**—shared markup or CSS is not grounds for reviewing only one. The states most likely to break are the hardest to reach (empty, error, max-length text)—capture those first, not just the easy populated one. Reset state between cells (theme, localStorage, scroll, seeded data leak across a reused page) and confirm the intended state is present before capturing; for variant controls, the postcondition must assert the visible icon and label, not merely an underlying boolean.

Write the matrix out explicitly as a checklist (one todo per cell) before capturing, so coverage is auditable and nothing is silently dropped.

**Write a geometry contract before capture whenever alignment, symmetry or fixed-canvas composition matters.** List every relationship the result is intended to satisfy, including relationships to the canvas—not only relationships between peer elements. Translate user language such as “72 px from both sides”, “centred”, “same baseline” or “full width” into numeric assertions and keep those assertions unchanged through every repair and rerender. A replacement check does not close the original defect: proving that two headings align with each other does not prove that either heading has the required canvas inset.

**Treat route fidelity as a closure gate.** Record each cell's capture level before shooting: `real route`, `authenticated iframe`, or `component harness`. A harness can close a component-level cell, but it can never close a product-route cell because it omits page-shell behaviour such as headers, main-container padding, navigation, fixed bars, and route wrappers. For every changed product route, require at least one capture through the real route (or authenticated same-origin iframe) at 390px and one desktop width, and assert the expected pathname, product header, and route-specific content before capture. If auth or framing prevents this, mark the route cell `unreviewed`; do not rename a harness shot “full” or report complete route coverage.

## Step 2: Capture

Full recipes—project-local Playwright, the global Playwright CLI fallback, the logged-in-Chrome iframe recipe for authenticated apps, and static-HTML `file://` capture—are in **`references/capture-recipes.md`**. Read it before capturing. Key rules that govern review quality:

- **Capture undistorted, inspect at native resolution.** Capture at devicePixelRatio 2 with no CSS `transform: scale()` on the target—resampling blurs the fractional edges and small gaps you are hunting for. A 12px gap is visible in a native-size image; it disappears only when the image is reviewed as a **downscaled thumbnail**. So never review a full-page shot as a thumbnail—view it 1:1 or slice it.
- **Preserve the complete canvas for composition checks.** Do not crop away an outer edge before measuring margins, centring or symmetry. Review a tight crop afterwards for glyph or component detail, but bind every canvas-edge assertion to the uncropped artifact.
- **Measure geometric deltas; visually confirm optical balance.** When two edges look almost-aligned or a bar looks slightly short, read `getBoundingClientRect()` on both elements and compare the numbers. For mixed-content controls such as icon-label buttons, measure the control box and complete visible content group, then inspect the visible ink—but do not treat equal DOM centres as proof of optical balance. Different glyph silhouettes and text shapes distribute visible weight differently; review tight native-resolution crops of every variant side by side.
- **Fixed/sticky UI needs real viewport shots, not `fullPage`.** A full-page capture does not reproduce a fixed bar at a real scroll position. Capture ordinary viewport screenshots at the top and bottom of the scroll, with overlays open, to check what fixed elements cover.
- **A sticky header makes the top viewport mandatory.** Capture the real route at scroll position 0 with the header and first content group visible together. Measure the vertical gap from `header.bottom` to the first content container's `top`; a component crop or harness cannot verify this relationship.
- **A tool that can't open a local file is not a reason to skip review.** If the browser driver refuses `file://`, serve the folder on a temporary `127.0.0.1` server and review over HTTP (recipe in `references/capture-recipes.md` §3).
- For apps needing an authenticated session, use the **iframe recipe**, not extension window-resizing (which is unreliable). The recipe includes a load-success assertion—a blank frame from `X-Frame-Options`/CSP is an environment failure, not an app defect; never report it as one.

## Step 3: Measure in code, then review by eye

Half the checklist is arithmetic and should not be eyeballed at all—eyeballing is what lets a 12px error survive. Run the **measurement sweep first** (one injected JS pass per page—script in `references/capture-recipes.md`), which computes items 1, 2's declared cross-region gaps, 3, 4, 5, 6, 9, 11 and 14 below and emits a list of numeric violations. Check 10 uses a separate targeted control/group measurement, and check 12 uses the visible-bounds helper for declared fixed-canvas relationships; both are followed by visual review. Then review the flagged violations plus the visual parts of items 2, 7, 8, 10, 11, 12, 14 and 15 that code cannot settle, and item 13, which is all judgement. Arithmetic is authoritative for geometric relationships; it is supporting evidence for optical relationships.

Checklist (code-measured items marked ⚙, visual items 👁):

1. ⚙ **Alignment of edges that should line up.** Breadcrumb vs artwork/content left edge; card vs list-item edges; header vs body content; label columns. The sweep flags three ways edges drift: cross-region pairs you name explicitly; the **left edge of the same inner element across siblings in a list** (a row that indents because it lacks an icon or wrapper is the classic miss); and, with no selectors, **near-miss edges** anywhere on the page—block edges 2–24px apart, such as a header 16px left of the body or three right edges inside one card. Confirm a flagged delta is not a deliberate optical adjustment before reporting it.
2. ⚙+👁 **Vertical rhythm and grouping.** For shell-to-content and other cross-region boundaries, declare gap pairs before capture (for example `header -> first card`) with their intended minimum/maximum and measure `next.top - previous.bottom`; zero or collapsed gaps are structural defects, not taste calls. Then review rhythm by eye: related elements tight (≈8–12px), generous space *between* groups. Flag two failures—a gap ~2× its siblings (a doubled margin/stray wrapper), and between-group spacing applied *within* a group so an element detaches (a heading floating above its own action cluster). On sparse/hero screens, apply the **squint test**: blur or heavily downscale the capture—related elements should merge into one group, unrelated ones stay separate; a title that reads as its own blob when it belongs to the cluster below is a grouping defect. These are low-confidence leads only when the intended range is not known—confirm the grouping before flagging.
3. ⚙ **Elements reaching intended full width.** Progress bars, dividers, cards, buttons meant to span a container—the sweep flags any whose right edge falls short of the container's content edge.
4. ⚙ **Uniform sibling heights.** The sweep measures all siblings in a list and flags height variance—e.g. a row that grows with a 2-line title when its neighbours don't.
5. ⚙ **Nothing clipped or overlapped by fixed bars.** The sweep flags elements intersecting a fixed/sticky bar's rect and content with `scrollWidth > clientWidth`. Confirm visually on a **real viewport** (not a full-page shot) with overlays open.
6. ⚙ **Tap targets ≥44 CSS px** on mobile surfaces. The hit box is invisible in a screenshot—the sweep flags interactive elements whose bounding box is under 44px.
7. 👁 **Text wrapping and truncation.** Flag awkward wraps (one orphan word), mid-word breaks, and truncation that hides meaning or lacks an ellipsis.
8. 👁 **Light AND dark theme** if the surface supports both—review both, do not assume the second inherits correctly (contrast, borders, and images often break in one).
9. ⚙ **Layout balance on sparse screens.** A login card, empty state, or centred hero sitting in a large empty area should be centred in that space, not stuck near the top. The sweep measures the primary block's centre against the viewport centre and flags a large imbalance (allowing a modest optical lift). **Verify centring by this number, never by eyeballing "looks centred"**—a block at 40vh looks roughly centred in a thumbnail but is ~90px too high on a 900px screen.
10. ⚙+👁 **Optical balance of mixed-content controls.** For buttons, chips, tabs, and similar controls containing an icon plus text, distinguish three centres: the control box, the complete icon-label group, and the visible ink. Measure the first two, then inspect tight 1:1 crops of **every content variant** side by side; use a centreline overlay or foreground-pixel bounds when the imbalance is subtle. A geometrically centred label can still make the combined control look left- or right-heavy, and an optically balanced result may require a small asymmetric offset. The visual verdict governs optical balance, while the measurements make that judgement explicit and reproducible. See `references/capture-recipes.md` for the control-crop workflow.
11. ⚙+👁 **Readable measure and inline-content integrity.** Body prose should normally stay within 65–75 characters per line—roughly two to three alphabets. Pass the affected prose selectors to the sweep; it flags sufficiently long blocks wider than 75 `ch`, links whose rendered line boxes escape their text container, and visible encoded-entity residue such as `&gt;`. Confirm exceptions such as code, tables and intentionally dense data visually. Also inspect long URLs, blockquotes and maximum-length copy at native resolution rather than assuming `overflow-wrap` works.
12. ⚙+👁 **Canvas-edge insets and visible-ink symmetry.** For fixed compositions, heroes, posters and any element expected to balance against the viewport or canvas, measure all declared outer insets independently. DOM boxes are insufficient for typography and irregular graphics. For flat or near-flat foreground colours, also measure visible foreground-pixel bounds on the uncropped raster with `scripts/measure_visible_bounds.py`, one region per heading or visual band. Declare the capture DPR; the helper reports both image-pixel and CSS-pixel margins. When the user supplies an exact margin, require that value within a declared tolerance—normally 1 CSS px for raster ink—and report left and right numbers even when they pass. For gradients, shadows or multicolour artwork, use a purpose-built foreground mask rather than pretending a single target colour covers the visible ink. Visually confirm that antialiasing, transparency or texture did not contaminate the mask.

13. 👁 **Copy earns its place (the cue test).** Every secondary string (captions, subtitles, intros, ledes, footers, hints, menu-item second lines) starts as **cut** and stays only with a test letter. Delete it in your head, then ask whether a first-time user would (a) fail to find or do something, (b) make a wrong or costly decision, (c) miss a consequence they care about, or (d) lose an accessible name. None of these: cut it. Only (a): fix the visual cue (hover background, chevron, disclosure, a label on the control) and cut the sentence. A shorter version of a failing string still fails: the verdicts are keep, cut, cue and label. The page's own text around mock-ups counts as much as the text inside them; sample content inside a mock-up (document text, chat messages) is not copy. Six shapes always fail:
    - **affordance narration**: how to use what is visible ("Click a row to expand", "Read the headlines; open only what you need");
    - **how-it-works narration**: "Changes save automatically", "Starts in about a second", "Top of Up Next on your iPhone";
    - **reassurance and restated status**: soothing prose, counts the UI already shows, "Echo voice · 1.5× · 6 min" under a menu;
    - **decorative labels**: taglines, subtitles and eyebrow labels that say nothing once the heading is covered;
    - **captions that repeat**: "Up Next." under a frame titled Up Next, "Web page." under a browser mock-up;
    - **disclaimers and provenance**: "Sample text is invented…", "Mock-ups only: interfaces are approximations", "Some of it already works". Caveats about the page go in chat.
    Keyboard shortcuts belong behind a `?` key or tooltip. The test cuts both ways: an unlabelled control whose meaning isn't visible (five bare squares) fails (d) and needs a label.
14. ⚙+👁 **Controls in proportion.** Controls serve the content beside them. The sweep flags a control cluster taking more than 30% of its row (`control-share`) and a short-label button stretched across most of its container (`button-spans-line`). By eye, flag primary styling on a secondary action, controls of different heights in one bar, reserved space that stays empty, and a row highlighted as selected before anyone acts.
15. ⚙+👁 **Text colour follows importance.** Grey is for metadata a reader can skip: dates, counts, bylines, file types, labels. Text that carries content the reader needs (a post's summary or description under its title, a card's one-line description, a lede, an error, the consequence of an action, a comment's words) is in the main text colour, whatever its size. Hierarchy between a title and the text under it comes from size, weight and position, never from greying the second line: a title, its summary, then its metadata is three tiers, and a grey summary squashes them into two. For each heading with text under it, ask which line a reader decides by; if it is grey, flag it, even when it passes WCAG contrast. Measure it: read the computed `color` of every text block within the first 200px under each heading and compare its relative luminance with the body text's; flag content text more than 10% lighter (light theme) or darker (dark theme) than body text. Also flag link-coloured text that is not a link.

**Cross-cell comparison pass.** Several defects are only visible *across* captures, never within one: the same primitive rendered 4px differently on two routes, a row height that drifts between screens, a dark theme that a single dark shot can't prove consistent, or Play looking balanced while Pause does not. After the per-capture pass, group the same component across cells and compare routes, breakpoints, themes, and content variants side by side. For an incremental (non-greenfield) change, compare against an existing baseline when one is safely available. Do not stash, switch or otherwise mutate the current worktree solely to produce a visual baseline; if no baseline is available, note that and proceed with the absolute checklist.

## Step 4: Report

Two required parts: a coverage ledger (proves what was reviewed) and the defect list (what's wrong).

**Coverage ledger — mandatory in every report, defects or not.** One row per matrix cell:

`cell | route | capture level | shell assertions | viewport W×H @ DPR | verified state | evidence path | checklist 1–15 verdicts | defect IDs (or "unreviewed: <reason>")`

Closure rule: **planned cells = reviewed cells + explicitly-unreviewed cells**, and every reviewed cell must point to an evidence file that exists. A product-route cell also requires `real route` or `authenticated iframe` plus successful shell assertions; a `component harness` entry leaves that route cell unreviewed even when its component checks pass. This is what catches the skipped desktop pass, the missing page shell, the absent state variant, and the duplicate "dark" capture—finding one defect does not excuse leaving the other cells unproven. A cell that couldn't be captured (auth, framing block, environment) is listed as `unreviewed: <reason>`, never silently passed.

The ledger keeps coverage honest, but a cell can be **discharged cheaply**—"reviewed" doesn't require the model to stare at every capture. A cell whose measurement sweep is clean and (for an incremental change) whose baseline diff is zero can be closed as `reviewed: sweep-clean, unchanged from baseline`. Real model attention is then spent only on the handful of new or changed cells. For large changes, `references/capture-recipes.md` covers parallelising the review across subagents and diff-gating against a baseline.

**Defect list — numbered, most severe first,** written so a fix agent can reproduce and know when it's fixed. Keep the observed fact separate from the suspected cause; do not hand over a prescribed fix as if it were fact (a blind `min-height` can clip longer content). Each defect:

- **ID + severity** — high (broken/clipped/unusable), medium (visible inconsistency), low (polish).
- **Expected** — the intended state ("bar reaches the 16px container padding").
- **Observed + measured delta** — the fact, with numbers where relevant ("right edge x=366; container content edge x=378; 12px short").
- **Reproduction** — the exact cell: route, viewport W×H, DPR, theme, content fixture, overlay, scroll position.
- **Evidence** — absolute path to the capture (and crop bounds) that shows it.
- **Scope** — other cells affected, and a passing counterexample cell if one exists (consolidate one root cause across cells into one defect).
- **Code pointer + cause hypothesis** — the file/component and a *labelled* hypothesis ("likely `EpisodeRow.tsx` row height keyed off title—hypothesis, not verified").
- **Acceptance check** — the visual condition that means it's fixed ("all rows equal height with 1- and 2-line titles at 390px").

## Additional resources

- **`references/capture-recipes.md`** — Playwright commands (local + global CLI fallback), the state-aware matrix loop, the logged-in-Chrome iframe recipe with load/theme/DPR assertions, static-HTML `file://` capture and slicing, DPR-correct cropping, semantic readiness waits, the **measurement sweep** script (§5), and **parallel review + baseline diff-gating** for large changes (§6).
