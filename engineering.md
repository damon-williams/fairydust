# Engineering

- **One command checks everything:** `pytest` runs every test. Every change keeps it green, and CI runs exactly this on every pull request.
- **Tests run offline:** no real model call, no key, no database, no Redis. Fake the model client, the database and the cache. A test that needs running services carries the `api`, `integration` or `e2e` marker and is skipped by default.
- **Tests come with the change:** every behavior change comes with a test that fails without it. Tests live under `tests/`, mirroring the service or shared module they cover.
- **The live app comes first:** never remove or rename an existing route, a request field or an answer field. New request fields are optional with a default that keeps today's behavior for the current App Store version.
- **Branches:** pull requests target `develop`. Nothing is merged or pushed to `main`.
- **Data only grows:** schema changes go in `create_tables()` in `shared/database.py` as `CREATE TABLE IF NOT EXISTS` or `ADD COLUMN IF NOT EXISTS`. No `DROP`, no destructive `ALTER`, no rewriting stored rows.
- **Raw SQL with parameters:** asyncpg with `$1` placeholders. No ORM, and never build SQL from user input. Read JSONB columns with `parse_jsonb_field()`.
- **Model names live in one place:** code reads the model from the shared model settings module. A model name typed anywhere else is a review finding.
- **DUST costs are server-side:** never accept a cost from the client.
- **Service URLs come from the environment:** use `ENVIRONMENT` to pick staging or production. Never hard-code a production URL.
- **Secrets:** read from the environment. `.env.example` lists every variable with a fake value. The repository is public, so no key, token or user data in code, tests, fixtures or documents.
- **Children's content:** story changes keep the existing age and bedtime safety instructions to the model. Never remove or loosen them.
- **Failures are never silent:** a failed story returns an error the app can show. Log the failure with enough context to find it.
- **Format what you touch:** run `black --config pyproject.toml` and `ruff check --fix` on the files a change edits. Never reformat files the change does not otherwise touch.
- **Dependencies:** add one only when it removes real work, pin it, and add it to the service's own `requirements.txt` (each service image installs only its own). Say why in the pull request.
- **Shared code is shared:** a change under `shared/` affects every service. Say which services it touches in the pull request.
- **Admin screen:** a change under `services/admin-ui` is not live until it is built and copied to `services/admin/static`, with the version bumped in the three places `CLAUDE.md` lists.
- **Small changes:** one outcome per pull request.
