# Visual review

A skill that has your agent screenshot, measure and copy-check an interface before anyone else sees it. It catches the misalignments, clipped content, uneven spacing and skipped screens that tests and code review miss.

![A podcast app screenshot at 390×640 next to the skill's defect list: a fixed dock covering the last row, a progress bar 22 px short, an uneven gap, an indented label and 30 px tap targets](./assets/visual-review-example.png)

A run on the skill's own test page. The worst defect, a fixed dock covering the last row, shows up only in a real viewport screenshot, not a full-page one.

## What it does

1. Plans which screens, widths and states to capture from what changed, so it skips the redundant cells without missing the screens nobody thought to check.
2. Captures each cell at 2× pixel density and runs a measurement script that turns alignment, full-width, row heights, tap targets and centring into numbers.
3. Checks every visible string against a cue test: copy that only explains what's already on screen gets cut.
4. Reports a coverage ledger, which proves every planned cell was reviewed or says why not, plus a numbered defect list a fix agent can act on.

## Requirements

1. Python with [Playwright](https://playwright.dev/python/) for captures, and Pillow for the visible-ink margin helper.
2. A browser-driving tool such as Claude in Chrome, for apps that need a logged-in session.

## Installation

```bash
npx skills add HartreeWorks/skill--visual-review
```

## Try it

Ask your agent:

```text
Run a visual review of the settings page I just changed, at mobile and desktop widths.
```

Your agent captures the affected screens, runs the measurement sweep, and replies with a coverage ledger and a defect list ordered by severity, with measured deltas and the screenshot behind each one.

To check that the skill still catches what it should, point a fresh agent at the planted-defect pages in [test-fixtures/](./test-fixtures/).

## Updates

At most once a day, the skill checks for a new release. When there is one, your agent shows what changed, reviews the code changes, and asks whether to update now, update automatically from now on, or not now. Automatic updates wait three days after a release first appears. To stop the checks, ask your agent to run `scripts/check-update.sh --off`.

## Documentation

See [SKILL.md](./SKILL.md) for complete documentation and usage instructions. Capture mechanics and the measurement script are in [references/capture-recipes.md](./references/capture-recipes.md).

## About

Created by [Peter Hartree](https://x.com/peterhartree) of [AI Wow](https://wow.pjh.is).

Find more skills at [HartreeWorks/skills](https://github.com/HartreeWorks/skills).
