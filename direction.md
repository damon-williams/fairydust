# Direction

fairydust is the backend for a bedtime story app: a parent gets a new, calm story with their own child in it, every night.

## It is

- A story service first. Story generation, saved stories and the characters in them are the core.
- Bedtime by default: calm, age-fitted, ending at sleep.
- The same accounts, sign-in and DUST balance that exist today.
- A backend for a live App Store app. What that app calls keeps working.
- Measured by one number: how many story makers come back on other nights.

## It is not

- A platform for many mini-apps. No new mini-apps, and no new features for recipes, fortunes, games, images or videos.
- A place to remove things yet. No mini-app's code, data or endpoints are deleted in this release.
- A second product. No separate user system and no separate DUST system for stories.
- A sharing or publishing tool. No share links, no PDF or print export, no ready-made themed characters in this release.
- A pricing change. DUST costs and the DUST system stay as they are.
- A mobile or website project. Those live in their own repositories.

## Principles

- The live app comes first: an existing endpoint never changes its address, inputs or answer shape.
- Staging only: automated work lands on `develop`. Only the owner promotes to `main`.
- Stored data only grows: add columns and tables, never drop or rewrite.
- A change that cannot be tested without live services is not finished.

## Current release

See `PRD.md`.
