---
name: visual-review
description: Structured visual QA for UI — a breakpoint/state screenshot matrix, alignment checklist, and coverage ledger. Auto-run ONLY after non-trivial UI work on a real software application or product (e.g. a podcast app, a shipping web app, or a shared interface component that renders across product surfaces), before reporting that work done. Always run when the user explicitly asks for a visual review, visual QA, screenshot review, or polish pass — that explicit request overrides every exclusion here. Otherwise do NOT run: never auto-fire on throwaway or internal artefacts (architecture diagrams, HTML/Markdown explainers, Lavish pages, one-off mockups, slides, Roughdraft or planning docs) or on trivial one-line UI tweaks — a quick render smoke-check by the creating skill is enough for those.
---

# Visual review

Code review, tests, and typecheck cannot see visual defects. Misalignments, inconsistent row heights, elements not reaching full width, clipping behind fixed bars, awkward text wrapping, unreviewed desktop screens, skipped pages—all pass green and look wrong. Most of these defects are obvious once a screenshot is in front of you; the failure mode is not capturing and looking, not inability to notice.

This skill is the **review discipline**: a matrix that guarantees coverage, a checklist applied to every capture, a coverage ledger that proves it, and a report format handed straight to an implementation agent. It is not a capture tool—capture mechanics live in `references/capture-recipes.md`. Related prior art that this skill does not duplicate: the `webapp-testing` skill, compound-engineering's `design-iterator`/`design-implementation-reviewer` agents, and the `/verify` skill handle capture and iteration; this handles the *looking*—defect detection, not taste. For the opinionated design pass (is the spacing rhythm, grouping, and hierarchy actually *good*, not merely un-broken), hand off to the `impeccable` skill; this skill flags where something looks off, `impeccable` decides what good looks like.

## Scope gate

Run the full workflow for:

- non-trivial changes to product UI in a real software application or product, whether shipping or still in active development;
- reusable interface components whose changes affect product surfaces;
- any surface when the user explicitly requests one of the full visual-review activities named in the skill description.

When there is no explicit full visual-review request, do not invoke this skill for disposable internal artefacts whose purpose is thinking or feedback rather than presentation quality. Examples include temporary Lavish pages, architecture diagrams, internal HTML explainers, Roughdraft review documents, and one-off planning surfaces.

For those temporary artefacts, perform only a quick render smoke-check as part of the creating skill's normal workflow: open one representative view, confirm the content renders, check for catastrophic clipping or overflow, and hand it over. Do not build a breakpoint/state matrix, run measurement sweeps, produce a coverage ledger, or describe the smoke-check as a full visual review.

Reuse or external sharing does not by itself escalate an excluded artefact: architecture diagrams, HTML/Markdown explainers, Lavish pages, slides, Roughdraft documents, and planning surfaces get a smoke-check regardless of where they end up. If presentation quality matters for one of these, the user asks for a visual review explicitly — an explicit request always runs the full workflow. Automatic escalation applies only to product UI in a real software application, per the Scope gate above.

## When to run

Run after implementing or modifying non-trivial in-scope product UI, before reporting the work as done. Also run whenever the user explicitly asks for a visual review, whatever the surface. Do not run for trivial one-line UI tweaks, or for the excluded internal artefacts named in the Scope gate—a quick render smoke-check is enough there. A change to a shared component (a card, a list row, a header) means reviewing **every product surface that renders it**, not just the screen that motivated the change. Implementation subagents that verified with tests/typecheck have not done this—run a dedicated visual pass over their output; do not declare product UI work done on green tests alone.

## Step 1: Scope, then build the review matrix

**Scope first — the full cross-product is the worst case, not the default.** Identify which axis the change actually affects and fan out on that one, holding the others at a single representative value. A title-wrapping tweak fans out on the 1-line/2-line **state** at one screen and one width—not at every breakpoint. A colour-token change fans out on **theme** (light/dark), where breakpoint is irrelevant. Only a change that plausibly moves all three axes—a global layout primitive, a shared token, top-level CSS—warrants the real cross-product. Scoping well turns O(screens × breakpoints × states) into roughly O(screens + breakpoints + states), usually a 5–10× cut with near-zero coverage loss because the dropped cells were redundant.

Then enumerate the scoped matrix across the three axes. Within that scoped plan, do not silently skip a cell because it "probably didn't change"—missed defects cluster precisely on the cells assumed unchanged: desktop screens never screenshotted, a detail page skipped entirely, a state variant never opened.

1. **Every affected screen — derived from the diff, not recalled.** Start from `git diff --name-only`. For each changed component, find where it renders: grep direct render sites (e.g. every `<EpisodeCard`), but also trace indirect composition—shared layout providers, slots, re-exports, route configs, and global CSS / design tokens the diff touched (a token or global-CSS change affects *every* screen). Cross-check the list against the app's route inventory (router file, sitemap). List any surface you deliberately exclude, with the reason.
2. **Every breakpoint the change renders at — test boundaries, not just representatives.** Minimum: **390px** (mobile) and **≥1280px** (desktop). For each CSS breakpoint the change crosses (e.g. `min-width: 768px`), capture **just below and at** it (767px *and* 768px)—failures live on the far side. Add one **short-viewport** height (e.g. 390×640) when fixed, sticky, or `vh`-based UI changed.
3. **Relevant states — each one actually reached and verified.** Empty vs populated; 1-line vs 2-line (or truncated) text in the same row/card; overlays open (mini player, bottom sheet, modal, dropdown); loading/skeleton; error; light and dark theme if the surface supports both. The states most likely to break are the hardest to reach (empty, error, max-length text)—capture those first, not just the easy populated one. Reset state between cells (theme, localStorage, scroll, seeded data leak across a reused page) and confirm the intended state is present before capturing.

Write the matrix out explicitly as a checklist (one todo per cell) before capturing, so coverage is auditable and nothing is silently dropped.

## Step 2: Capture

Full recipes—project-local Playwright, the global Playwright CLI fallback, the logged-in-Chrome iframe recipe for authenticated apps, and static-HTML `file://` capture—are in **`references/capture-recipes.md`**. Read it before capturing. Key rules that govern review quality:

- **Capture undistorted, inspect at native resolution.** Capture at devicePixelRatio 2 with no CSS `transform: scale()` on the target—resampling blurs the fractional edges and small gaps you are hunting for. A 12px gap is visible in a native-size image; it disappears only when the image is reviewed as a **downscaled thumbnail**. So never review a full-page shot as a thumbnail—view it 1:1 or slice it.
- **Measure suspected small deltas in the DOM, don't eyeball them.** When two edges look almost-aligned or a bar looks slightly short, read `getBoundingClientRect()` on both elements and compare the numbers. Screenshots are for gestalt problems (wrapping, rhythm, clipping); pixel deltas are a measurement, not a judgment call.
- **Fixed/sticky UI needs real viewport shots, not `fullPage`.** A full-page capture does not reproduce a fixed bar at a real scroll position. Capture ordinary viewport screenshots at the top and bottom of the scroll, with overlays open, to check what fixed elements cover.
- For apps needing an authenticated session, use the **iframe recipe**, not extension window-resizing (which is unreliable). The recipe includes a load-success assertion—a blank frame from `X-Frame-Options`/CSP is an environment failure, not an app defect; never report it as one.

## Step 3: Measure in code, then review by eye

Half the checklist is arithmetic and should not be eyeballed at all—eyeballing is what lets a 12px error survive. Run the **measurement sweep first** (one injected JS pass per page—script in `references/capture-recipes.md`), which computes items 1, 3, 4, 5, 6, and 9 below and emits a list of numeric violations. Then the model reviews only the flagged violations plus the genuinely visual items (2, 7, 8) that code can't judge. This is faster than applying the checks to every screenshot *and* more accurate—measured defects are caught deterministically, not by a lucky glance.

Checklist (code-measured items marked ⚙, visual items 👁):

1. ⚙ **Alignment of edges that should line up.** Breadcrumb vs artwork/content left edge; card vs list-item edges; header vs body content; label columns. The sweep flags two ways rows drift: cross-region pairs you name explicitly, and—crucially—the **left edge of the same inner element across siblings in a list** (a row that indents because it lacks an icon or wrapper is the classic miss). Confirm a flagged delta is not a deliberate optical adjustment before reporting it.
2. 👁 **Vertical rhythm and grouping.** Spacing encodes structure: related elements tight (≈8–12px), generous space *between* groups. Flag two failures—a gap ~2× its siblings (a doubled margin/stray wrapper), and between-group spacing applied *within* a group so an element detaches (a heading floating above its own action cluster). On sparse/hero screens, apply the **squint test**: blur or heavily downscale the capture—related elements should merge into one group, unrelated ones stay separate; a title that reads as its own blob when it belongs to the cluster below is a grouping defect. These are low-confidence leads (spacing is partly taste)—confirm the intended grouping before flagging, and defer the opinionated fix to `impeccable`.
3. ⚙ **Elements reaching intended full width.** Progress bars, dividers, cards, buttons meant to span a container—the sweep flags any whose right edge falls short of the container's content edge.
4. ⚙ **Uniform sibling heights.** The sweep measures all siblings in a list and flags height variance—e.g. a row that grows with a 2-line title when its neighbours don't.
5. ⚙ **Nothing clipped or overlapped by fixed bars.** The sweep flags elements intersecting a fixed/sticky bar's rect and content with `scrollWidth > clientWidth`. Confirm visually on a **real viewport** (not a full-page shot) with overlays open.
6. ⚙ **Tap targets ≥44 CSS px** on mobile surfaces. The hit box is invisible in a screenshot—the sweep flags interactive elements whose bounding box is under 44px.
7. 👁 **Text wrapping and truncation.** Flag awkward wraps (one orphan word), mid-word breaks, and truncation that hides meaning or lacks an ellipsis.
8. 👁 **Light AND dark theme** if the surface supports both—review both, do not assume the second inherits correctly (contrast, borders, and images often break in one).
9. ⚙ **Layout balance on sparse screens.** A login card, empty state, or centred hero sitting in a large empty area should be centred in that space, not stuck near the top. The sweep measures the primary block's centre against the viewport centre and flags a large imbalance (allowing a modest optical lift). **Verify centring by this number, never by eyeballing "looks centred"**—a block at 40vh looks roughly centred in a thumbnail but is ~90px too high on a 900px screen.

**Cross-cell comparison pass.** Several defects are only visible *across* captures, never within one: the same primitive rendered 4px differently on two routes, a row height that drifts between screens, a dark theme that a single dark shot can't prove consistent. After the per-capture pass, group the same component across cells and compare them side by side. For an incremental (non-greenfield) change, compare against an existing baseline when one is safely available. Do not stash, switch or otherwise mutate the current worktree solely to produce a visual baseline; if no baseline is available, note that and proceed with the absolute checklist.

## Step 4: Report

Two required parts: a coverage ledger (proves what was reviewed) and the defect list (what's wrong).

**Coverage ledger — mandatory in every report, defects or not.** One row per matrix cell:

`cell | route | viewport W×H @ DPR | verified state | evidence path | checklist 1–9 verdicts | defect IDs (or "unreviewed: <reason>")`

Closure rule: **planned cells = reviewed cells + explicitly-unreviewed cells**, and every reviewed cell must point to an evidence file that exists. This is what catches the skipped desktop pass, the missing page, the absent state variant, and the duplicate "dark" capture—finding one defect does not excuse leaving the other cells unproven. A cell that couldn't be captured (auth, framing block, environment) is listed as `unreviewed: <reason>`, never silently passed.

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
