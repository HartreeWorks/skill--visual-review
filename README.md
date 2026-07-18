# Visual review

A Claude Code skill for structured visual QA of UI — a breakpoint/state screenshot matrix, an alignment and measurement checklist, and a coverage ledger for catching the visual defects (misalignment, inconsistent row heights, clipping, awkward wrapping, skipped screens) that code review, tests, and typecheck can't see.

## Documentation

See [SKILL.md](./SKILL.md) for complete documentation and usage instructions. Capture mechanics live in [references/capture-recipes.md](./references/capture-recipes.md), and a self-test harness with planted defects lives in [test-fixtures/](./test-fixtures/).

## Installation

```bash
# Run install
npx skills add HartreeWorks/skill--visual-review

# When asked "Which agents do you want to install to?", select "Claude Code"
# in addition to the default "Universal" list.
```

If you get "command not found", [install Node](https://github.com/HartreeWorks/skills/blob/main/how-to-install-node.md) then try again.

## About

Created by [Peter Hartree](https://x.com/peterhartree). For updates, follow [AI Wow](https://wow.pjh.is), my AI uplift newsletter.

Find more skills at [HartreeWorks/skills](https://github.com/HartreeWorks/skills).
