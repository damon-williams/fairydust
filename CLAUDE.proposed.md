# Proposed changes to CLAUDE.md

`CLAUDE.md` already exists and has an uncommitted edit, so it was left alone. These are the changes this release needs. Apply them by hand, or say the word and they get applied.

## 1. Add one line at the very top

```markdown
@AGENTS.md
```

Why: Claude Code loads `CLAUDE.md`; the factory's other agents load `AGENTS.md`. This line makes both read the same four documents (`PRD.md`, `direction.md`, `architecture.md`, `engineering.md`).

## 2. Replace the project overview

From:

> fairydust is a **mobile app backend** that powers a collection of AI-powered mini-apps using DUST (virtual currency) for AI operation costs.

To:

> fairydust is the backend for a bedtime story app. It still serves the older mini-apps for the version in the App Store today. See `direction.md`.

Why: the old line tells an agent that more mini-apps are in scope.

## 3. Fix the commands block

- Replace `./test.sh` with `pytest`. There is no `test.sh` in the repository.
- Replace "Format code (ALWAYS before commit) `./scripts/format.sh`" with: format only the files a change edits (`black --config pyproject.toml <files>` and `ruff check --fix <files>`). Why: the script reformats the whole repository, which buries a small change in a large diff.
- Remove `./scripts/commit.sh` from the list for agents. It formats, commits and pushes in one step.

## 4. Tighten the Git workflow lines

Keep "Work on `develop`" and "Never commit directly to main", and add: automated work opens pull requests against `develop` only; only the owner merges to `main`.

## 5. Correct one variable name

`REPICATE_API_TOKEN` is a typo. The code reads `REPLICATE_API_TOKEN`.
