# Capture recipes

Concrete mechanics for producing the screenshots the visual-review checklist is applied to. Priority order: project-local Playwright → global Playwright CLI → logged-in-Chrome iframe (for authenticated apps) → static-HTML `file://`. Capture at devicePixelRatio 2 with **no `transform: scale()` on the target**, then crop with DPR-correct coordinates.

## Priorities at a glance

| Situation | Recipe |
|-----------|--------|
| App with a dev server, no auth needed | Playwright (local, else global CLI) |
| App behind login / needs a real session | Logged-in-Chrome iframe |
| Standalone HTML / artifact file | Playwright `screenshot file://` `--full-page` |
| Fine detail on any of the above | Crop the component (DPR-correct) |

## 1. Playwright (preferred)

Use the project's own Playwright if installed (`npx playwright ...` or the project's test runner). Otherwise fall back to a global install—commonly the Python package, run via your venv's `python` (e.g. `python3` with the `playwright` package installed; the `playwright` on PATH is a standalone CLI with a *different, smaller* option set). Browser binaries are cached under `~/Library/Caches/ms-playwright`.

**The standalone CLI cannot do devicePixelRatio 2.** `playwright screenshot` supports `--viewport-size` but has **no `--device-scale-factor`** flag, so it only produces 1× images—useless for the fidelity this review needs. Use it only for a throwaay 1× glance:

```bash
# 1× only — the CLI has no DPR control. For DPR2 use the Python API below.
playwright screenshot --browser=chromium --viewport-size=390,844 \
  --wait-for-timeout=500 http://localhost:3101/episodes /tmp/episodes-390-1x.png
```

DPR 2, the measurement sweep, and state driving all require the **API**. Prefer the Python API here because it matches the global install; the Node API (`import { chromium } from 'playwright'`) is identical in shape and is the right choice inside a repo that has Node Playwright in its own `node_modules`—but it is not import-resolvable from an arbitrary repo, so don't reach for it globally.

### State-aware matrix loop (Python API)

Loops all three matrix axes (screen × width × **state**) at DPR 2 and names files by cell, so nothing is silently 2-D:

```python
# screenshot_matrix.py — run: python3 screenshot_matrix.py
from playwright.sync_api import sync_playwright

BASE = "http://localhost:3101"
screens = ["/episodes", "/episodes/123", "/settings"]
widths = [390, 767, 768, 1280]              # boundaries, not just representatives
# Each state: a driver (mutations before the shot) and a verify (postcondition).
states = {
    "populated": (lambda p: None,
                  lambda p: p.locator("[data-row]").first.wait_for()),
    "empty":     (lambda p: p.goto(f"{BASE}/episodes?empty=1"),
                  lambda p: p.get_by_text("No episodes").wait_for()),
    "dark":      (lambda p: p.evaluate("document.documentElement.setAttribute('data-theme','dark')"),
                  lambda p: p.wait_for_function("document.documentElement.getAttribute('data-theme')==='dark'")),
}

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in widths:
        for state, (drive, verify) in states.items():
            ctx = browser.new_context(viewport={"width": width, "height": 844},
                                      device_scale_factor=2)      # fresh context per state = no leakage
            page = ctx.new_page()
            for path in screens:
                page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
                page.locator("main").first.wait_for()             # screen-specific ready selector
                page.evaluate("document.fonts.ready")             # avoid FOUT-time captures
                drive(page); verify(page)                         # reach AND confirm the state
                name = path.strip("/").replace("/", "_") or "home"
                page.screenshot(path=f"/tmp/vr-{name}-{width}-{state}.png", full_page=True)
            ctx.close()
    browser.close()
```

For `file://` static pages (no dev server), swap `BASE` for the file URL and drop the readiness selectors.

**Readiness, not `networkidle`.** `networkidle` hangs on apps with long-polling, analytics beacons, reconnecting sockets, or other background traffic that never settles. Prefer `domcontentloaded` + a screen-specific ready selector + `document.fonts.ready` + a small bounded settle, as above.

**Theme needs a postcondition.** `page.emulateMedia({ colorScheme: 'dark' })` only works if the app keys off `prefers-color-scheme`. Apps using an HTML class / attribute / localStorage toggle ignore it—you would capture two *light* shots labelled light and dark. Drive the app's actual mechanism and assert its theme marker (as `verify` does above) before naming the file.

**Fixed/sticky UI:** add `fullPage: false` viewport shots at the top and bottom of scroll (`page.evaluate(() => scrollTo(0, 1e6))`) with overlays open. `fullPage: true` will not reproduce a fixed bar's real position.

## 2. Logged-in-Chrome iframe (authenticated apps)

When the app needs a real session, do **not** rely on the claude-in-chrome extension resizing the window—it is unreliable. Instead render the target inside a same-origin iframe of the exact width in an already-logged-in tab, at **1:1 (no scale)** so fidelity is preserved, and drive it with `contentWindow`.

Load the core browser tools first (one ToolSearch call), then:

1. **Navigate** a tab to the app origin (any same-origin page—the session cookie is shared).
2. With `javascript_tool`, **replace the body** with a full-scale fixed-width iframe:

```js
document.body.replaceChildren();                 // clear without innerHTML
document.body.style.cssText = 'margin:0;background:#333;';
const f = document.createElement('iframe');
f.id = 'vr';
f.src = '/episodes';                             // target route, same origin
f.style.cssText = 'width:390px;height:844px;border:0;';   // NO transform:scale — 1:1 for fidelity
document.body.appendChild(f);
```

3. **Assert it loaded before capturing.** A blank frame means `X-Frame-Options: DENY`, CSP `frame-ancestors 'none'`, a restrictive parent `frame-src`, or a redirect to a different auth origin blocked it—an environment failure, not an app defect. Check all three before trusting the capture; if any fails, mark the cell `unreviewed` and use Playwright with the session cookie instead:

```js
const fr = document.getElementById('vr');
const ok = (() => { try {
  return !!fr.contentDocument                                   // same-origin access works
    && new URL(fr.contentWindow.location.href).pathname === '/episodes'  // not redirected away
    && fr.contentDocument.body.childElementCount > 0;           // actually rendered
} catch { return false; } })();
// ok === false → framing blocked or wrong origin; do not screenshot this cell
```

4. **Drive it** via `document.getElementById('vr').contentWindow`:
   - Scroll: `contentWindow.scrollTo(0, 600)`
   - Change route/state: set `document.getElementById('vr').src = '/settings'` (re-assert load after)
   - Click inside: `contentWindow.document.querySelector('[data-testid="play"]').click()`
5. **Capture** with the extension's screenshot/zoom-region tools. Because the frame is 1:1, zoom-region crops keep native fidelity.

For desktop, set `width:1280px`. Chrome profile: use whichever profile holds the app's logged-in session.

## 3. Static HTML / artifacts

For a standalone `.html` file (or a built artifact), screenshot the `file://` URL full-page:

```bash
playwright screenshot --browser=chromium \
  --viewport-size=1280,900 --device-scale-factor=2 --full-page \
  "file:///path/to/page.html" /tmp/page-1280.png
```

`--full-page` produces one tall image. **Slice it before reviewing**—a tall image viewed as one thumbnail hides everything. Mind the DPR: a 900 CSS-px viewport at DPR 2 is **1800 image px** tall, so slice in image pixels (2× the CSS height):

```bash
# requires ImageMagick 7 (`magick`); on IM6 use `convert`. 900 CSS-px @ DPR2 = 1800 image-px slices.
magick /tmp/page-1280.png -crop x1800 +repage /tmp/slice-%03d.png
```

Review each slice at full resolution. Repeat the whole capture at 390px width for the mobile pass.

## 4. Crop for fine detail (DPR-correct)

Crop the specific component and view it large. **Coordinates are in image pixels, so multiply CSS coordinates by the DPR.** A 390×844 @ DPR 2 capture is a **780×1688** PNG—to crop the top card (CSS `390×220` at origin `0,120`) you must double every number:

```bash
# CSS region 390x220+0+120 at DPR2 → image region 780x440+0+240
magick /tmp/vr-_episodes-390-populated.png -crop 780x440+0+240 +repage /tmp/crop-firstcard.png
```

If unsure of the capture's real size, check it first (`magick identify /tmp/x.png`) and scale coordinates by `image_width / css_width`. Cleaner still: use a **Playwright locator screenshot** (`page.locator('[data-row]').first().screenshot({ path })`) which crops by element in CSS space and sidesteps the maths entirely.

Crop the pairs the checklist compares: a 1-line row next to a 2-line row (height uniformity), a container edge against the element meant to reach it (full-width), a breadcrumb over artwork (edge alignment). With the iframe recipe, the extension's zoom-region capture does this directly.

## 5. Measurement sweep (run before eyeballing)

Compute the arithmetic checklist items in code so the model reviews a short list of numeric violations instead of applying every check to every screenshot. Inject this once per page (Playwright `page.evaluate`, or the iframe's `contentWindow`), passing the container selectors relevant to the change. It returns violations for alignment, full-width, sibling-height variance, fixed-bar overlap/overflow, small tap targets, and layout balance (content centring on sparse screens):

```js
// sweep.js — page.evaluate(sweep, { rowSel:'[data-row]', alignSel:'.label', fullWidthSel:'.progress', fixedSel:'.mini-player,.bottom-nav', contentSel:'.auth-card' })
function sweep({ rowSel, alignSel, fullWidthSel, fixedSel, contentSel, tol = 1.5 }) {
  const out = [];
  const rect = (el) => el.getBoundingClientRect();
  // 4. sibling-height variance within each list container
  document.querySelectorAll(rowSel || '___none___').forEach((c) => {
    const hs = [...c.children].map((el) => Math.round(rect(el).height));
    const min = Math.min(...hs), max = Math.max(...hs);
    if (hs.length > 1 && max - min > tol) out.push({ check: 'height-variance', sel: rowSel, min, max });
  });
  // 1b. sibling left-edge alignment: the same inner element (e.g. the label) should
  // share a left edge across rows. Catches a row that indents because it lacks an icon.
  document.querySelectorAll(rowSel || '___none___').forEach((c) => {
    const ls = [...c.children].map((el) => Math.round(rect(el.querySelector(alignSel) || el).left));
    const min = Math.min(...ls), max = Math.max(...ls);
    if (ls.length > 1 && max - min > tol) out.push({ check: 'sibling-edge-misalign', sel: `${rowSel} > * ${alignSel || ''}`.trim(), min, max });
  });
  // 3. full-width: element right edge vs its container's content-box right
  document.querySelectorAll(fullWidthSel || '___none___').forEach((el) => {
    const p = el.parentElement, cs = getComputedStyle(p);
    const contentRight = rect(p).right - parseFloat(cs.paddingRight);
    const short = contentRight - rect(el).right;
    if (short > tol) out.push({ check: 'not-full-width', sel: fullWidthSel, shortPx: Math.round(short) });
  });
  // 5. fixed/sticky bars overlapping content, and horizontal overflow
  document.querySelectorAll(fixedSel || '___none___').forEach((bar) => {
    const b = rect(bar);
    document.querySelectorAll('main *').forEach((el) => {
      const r = rect(el);
      if (el.childElementCount === 0 && r.top < b.bottom && r.bottom > b.top && r.left < b.right && r.right > b.left)
        out.push({ check: 'fixed-bar-overlap', bar: fixedSel, node: el.className || el.tagName });
    });
  });
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + tol)
    out.push({ check: 'horizontal-overflow', by: document.documentElement.scrollWidth - document.documentElement.clientWidth });
  // 6. tap targets under 44 CSS px
  document.querySelectorAll('a,button,[role=button],input,select').forEach((el) => {
    const r = rect(el);
    if (r.width && (r.width < 44 || r.height < 44)) out.push({ check: 'small-tap-target', node: el.textContent?.trim().slice(0,20) || el.tagName, w: Math.round(r.width), h: Math.round(r.height) });
  });
  // 9. layout balance on a sparse screen: the primary content block should sit
  // centred in its empty space, not stuck to one edge. Only fires when there is
  // real empty space; tolerance allows a modest optical lift (content slightly high).
  if (contentSel) {
    const el = document.querySelector(contentSel);
    if (el) {
      const r = rect(el), vh = innerHeight, vw = innerWidth;
      const above = r.top, below = vh - r.bottom, emptyV = above + below;
      if (emptyV > 120 && Math.abs(above - below) > Math.max(24, emptyV * 0.15))
        out.push({ check: 'vertical-imbalance', sel: contentSel, above: Math.round(above), below: Math.round(below), hint: above < below ? 'too high' : 'too low' });
      const left = r.left, right = vw - r.right, emptyH = left + right;
      if (emptyH > 120 && Math.abs(left - right) > Math.max(24, emptyH * 0.1))
        out.push({ check: 'horizontal-imbalance', sel: contentSel, left: Math.round(left), right: Math.round(right) });
    }
  }
  return out;
}
```

For **item 1 (edge alignment)**, the sweep's `sibling-edge-misalign` check catches the common in-list case—a row that indents because it lacks an icon or wrapper (pass `alignSel` = the element whose left edge should be constant, e.g. `.label`). For cross-region pairs that should align but aren't siblings (breadcrumb vs artwork, header vs body), pass the specific pairs—they're change-specific, so hard to generalise: `[[ '.breadcrumb', '.artwork' ], ...]` and compare `rect(a).left` vs `rect(b).left`. The model still owns items 2, 7, 8 (rhythm, wrapping, theme)—code can't judge those. Treat sweep output as leads to confirm, not verdicts: a flagged "misalignment" may be a deliberate optical adjustment.

For **item 9 (layout balance)**, pass `contentSel` = the primary content block on a sparse screen (a login card, an empty state, a centred hero). The check flags when that block is stuck to one edge of a large empty area—the `vertical-imbalance`/`too high` case is the classic "login card floats near the top" defect. It only fires when there is real empty space (content doesn't fill the viewport) and tolerates a modest optical lift, so a deliberately slightly-high card won't trip it. **Verify centring by this measurement, never by eyeballing "looks centred"**—a block at 40vh reads as roughly centred in a thumbnail but is ~90px too high on a 900px screen.

## 6. For large changes: parallel review and diff-gating

When the scoped matrix is still large (a global primitive or token touched many surfaces), two ways to keep it fast:

**Parallelise the review.** The captures are one cheap Playwright run; the slow part is model attention, and it's embarrassingly parallel. Fan out one subagent per screen (or per breakpoint), each running the sweep + checklist over its slice and returning defects in the report schema; one synthesis pass dedups across cells and assembles the ledger. Use a fast, cheap model for the mechanical per-capture pass and a stronger model for synthesis and judgment.

**Diff-gate against a baseline.** For an incremental change, capture each cell before the change too (`git stash` → shoot into `/tmp/base/` → `git stash pop` → shoot into `/tmp/head/`), then pixel-diff:

```bash
# per cell: exit code / pixel count of differences (ImageMagick 7; IM6: `compare`)
magick compare -metric AE /tmp/base/vr-episodes-390-populated.png /tmp/head/vr-episodes-390-populated.png /tmp/diff.png 2>&1
```

A cell with zero (or sub-threshold) diff is recorded in the ledger as `reviewed: unchanged from baseline` and gets no further model attention. Only changed cells get the full sweep + checklist. Inverse signal worth checking: a cell you *expected* the change to affect that shows zero diff is itself a defect.

**Use a perceptual threshold, not exact pixels.** `-metric AE` counts every differing pixel, so antialiasing, font-hinting, and subpixel shifts make an unchanged cell look changed—and a noisy baseline diff is worse than none, because it erodes trust in the `unchanged from baseline` closure. Add a fuzz tolerance (`magick compare -metric AE -fuzz 2% …`) or use `pixelmatch` with a tuned `threshold` and `includeAA:false`. Treat a cell as changed only above a small pixel-count floor, not on the first stray pixel. (This is the one place the incumbents—Applitools, Percy—clearly beat a naive diff: they compare perceptually, not pixel-exact.)

## Squint test (checklist item 2 — grouping)

Grouping/rhythm is partly taste and isn't a `getBoundingClientRect` number, but the squint test operationalises it: blur a capture and check whether the intended groups still read as distinct blobs. Related elements should merge into one shape; unrelated ones stay separate. A title that stays its own blob when it belongs to the action cluster below (or two groups that blur into one) is a grouping/spacing defect—the classic case being between-group spacing applied *within* a group.

Do it browser-native (no extra dependency): apply a CSS blur before the screenshot.

```python
page.evaluate("document.documentElement.style.filter = 'blur(7px)'")
page.screenshot(path="/tmp/squint.png")   # then reset: filter=''
```

Prefer this in a live review—it's real gaussian blur at native resolution, DPR-consistent (radius is CSS px), and needs no extra tool. Only fall back to ImageMagick to squint a PNG you already have on disk with no live session (double the radius on a DPR 2 image): `magick shot.png -blur 0x14 /tmp/squint.png`.

View `/tmp/squint.png`. Treat findings as low-confidence leads and confirm the intended grouping; hand the opinionated fix to `impeccable`.

## Notes

- Wait for a semantic postcondition (ready selector + `document.fonts.ready`), not `networkidle`. Screenshotting mid-load produces false "clipping/empty" findings.
- Name files by matrix cell (`vr-<screen>-<width>-<state>.png`) so the coverage ledger and report can point at exact evidence.
- Fresh browser context per state; theme, localStorage, scroll, and seeded data leak across a reused page.
- Keep the dev server running for the whole pass; restarting between cells wastes time and can reset seeded state.
- **ImageMagick 7 (`magick`)** is installed here (via Homebrew); the slice (§3), crop (§4), and baseline-diff (§6) commands work as written. On a machine without it, `brew install imagemagick`, or use the Playwright-native alternatives: a **locator screenshot** (`page.locator(sel).screenshot()`) crops by element with no maths, and capturing at the target viewport height avoids slicing. Only the diff-compare genuinely needs an external tool (ImageMagick or `pixelmatch`).
