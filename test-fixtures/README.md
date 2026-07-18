# Test fixtures — self-test for the visual-review skill

Two 390px mobile wireframes with **deliberately planted visual defects**, plus a grading key. Use them to check that the skill (and whoever is following it) still catches the class of defect it's meant to — after editing the skill, or to calibrate a fresh agent.

## Files

- `podcasts.html` — podcast list screen (defects P1–P6: section-label misalignment, progress bar short of edge, inconsistent row heights, doubled gap, sub-44px tap targets, and a fixed-dock overlap that is **only visible on a real short viewport**, not a full-page shot).
- `settings.html` — settings screen (defects S1–S4: mid-word truncation without ellipsis, an overflowing/clipped value pill, a row whose missing icon misaligns its label, and an inset toggle).
- `GRADING-KEY.md` — the ground-truth defect list. **Do not show this to the agent under test.**

## How to run

1. In a fresh, context-free agent, point it at the two HTML files and tell it to follow `../SKILL.md` and `../references/capture-recipes.md` — nothing about the defects.
2. Capture with Python Playwright (`python3` with Playwright installed, `device_scale_factor=2`) at 390px and 1280px, and — critically — a short viewport (e.g. 390×640 scrolled to bottom) to expose the fixed-dock overlap.
3. Grade its reported defects against `GRADING-KEY.md`.

## Baseline

On the last run (2026-07), a context-free subagent caught **9/10** planted defects plus the coverage trap (it captured the short viewport unprompted and found the dock overlap), and even corrected an error in the grading key (S2's mechanism). The one miss (S3, missing-icon indent) prompted the `sibling-edge-misalign` sweep check — so that specific miss should now be caught. Expect ≥9/10; investigate any regression below that.
