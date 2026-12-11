# Architecture

Describes what is in the repository today, then what this release adds.

## Stack

- Python 3.11 (the version every service image uses), FastAPI, Pydantic 2.
- PostgreSQL 16 through asyncpg with raw SQL. No ORM.
- Redis 7 for sessions, one-time codes, rate limits and the app config cache.
- Anthropic and OpenAI for text, Replicate for images and video, called over HTTP.
- pytest with pytest-asyncio for tests; black and ruff for format and lint, configured in `pyproject.toml`.
- Railway for hosting, one Dockerfile per service (`services/*/Dockerfile`, chosen by `services/*/railway.json`).
- The admin screen is a React app in `services/admin-ui`, built by hand and copied into `services/admin/static`.

## How it runs

- Install: `pip install -r requirements-test.txt -r services/content/requirements.txt` on Python 3.11. A factory worktree gets this in `.venv` (see `.archon/config.yaml`), so there the commands below run as `.venv/bin/pytest` and `.venv/bin/python`.
- Develop: `docker-compose up` (Postgres, Redis and every service; content on port 8006)
- Start (production mode): `python services/content/main.py`, reading the port from `PORT` (default 8006). Each service starts the same way from its own folder.
- Health: `GET /health` answers `200` with `{"status": "healthy", "service": "<name>"}`
- Test everything: `pytest`. CI runs exactly this.
- The bet's command: `python scripts/bedtime_stats.py --days 14` (reads `DATABASE_URL`)

## Shape

- Six services share one Postgres database and one Redis: identity (8001), ledger (8002), apps (8003), admin (8004), builder (8005, being retired) and content (8006).
- `shared/` holds what every service uses: the database pool and schema (`shared/database.py`), the model client (`shared/llm_client.py`), the cost table (`shared/llm_pricing.py`), auth, Redis and the app config cache.
- The content service mounts one router per mini-app in `services/content/main.py`: stories, characters, recipes, inspiration, fortunes, would-you-rather, twenty questions, images and videos.
- Stories live in `services/content/story_routes.py` (generate, list, favorite, delete, config, image status and retry), with request and answer models in `services/content/models.py` and illustration code in `story_image_generator.py` and `story_image_service.py`.
- Services find each other by environment: `ENVIRONMENT` picks the staging or production Railway URLs. No production URL is hard-coded.
- Branches: `develop` deploys to staging, `main` deploys to production. Both deploy automatically on push.

## Data

- The schema is created and extended at service startup by `create_tables()` in `shared/database.py`, using `CREATE TABLE IF NOT EXISTS` and `ADD COLUMN IF NOT EXISTS`. A few one-off scripts sit in `migrations/` and `scripts/`.
- Users own stories (`user_stories`: title, content, length, audience, characters as JSON, metadata as JSON, favorite flag, word count, timestamps).
- Users own people and pets (`people_in_my_life`, with an `entry_type` of person or pet and a species for pets). A story's characters are copied into the story row.
- Each mini-app is a row in `apps` with its text model in `app_model_configs`; the stories app has the slug `fairydust-story`.
- DUST balances and transactions belong to the ledger service. The apps service decides what an action costs.

## How a story picks its model today

- Order: the cached app config, then `app_model_configs` in the database, then the global fallbacks fetched from the admin service, then a model name written in the code.
- Model names written in code appear in `story_routes.py`, the other mini-app routes, `shared/llm_client.py` (adapter list and emergency fallbacks), `shared/llm_pricing.py`, `shared/database.py`, three admin routes, `services/apps/routes.py` and two admin UI files.

## Tests today

- `pytest.ini` and `pyproject.toml` both carry pytest settings (markers `unit`, `integration`, `api`, `e2e`, `slow`; asyncio auto mode). Neither takes effect: `pytest.ini` opens with `[tool:pytest]` where pytest reads `[pytest]`, and its presence makes pytest skip `pyproject.toml`.
- `pytest` fails today: with no settings in force it collects the root-level `test_*.py` scripts, and three of them error on import.
- The only real test file is `tests/api/test_dust_consumption.py`, which needs the services running. Loose `test_*.py` scripts in the repository root are not part of the suite.
- There is no CI, and `CLAUDE.md` names a `./test.sh` that does not exist.

## This release adds

- A test suite that passes offline: unit tests fake the model client, the database and Redis. Tests that need running services keep their `api`, `integration` or `e2e` marker and are skipped by default.
- A GitHub Actions workflow that runs `pytest` on Python 3.11 for every pull request to `develop`.
- `scripts/bedtime_stats.py`: reads `user_stories`, counts distinct people with a story in the last N days and those with stories on 3 or more distinct UTC dates, prints both and the percent. The counting is a plain function tested without a database.
- One module in `shared/` that names the story text model and the helper model. Every default and fallback in the story path reads from it, and the cost table covers it.
- Bedtime as the default for story requests, with age-band instructions, and `stuffie` as a third character kind beside person and pet (added to the type, never replacing a value).
- One environment setting that turns the non-story routers off. Default: on.

## Boundaries

- Secrets come from the environment (`.env` locally, Railway in staging and production). `.env.example` lists them. Tests run with none set.
- The repository is public on GitHub. Nothing secret, and no user data, goes into a commit, a test fixture or a document.
- Every route that exists on `develop` today is treated as called by the live App Store app.
- If a model provider is down, the client retries and falls through its fallback list, then story generation returns an error to the app.
- The content service does not handle DUST. Charging happens outside it, through the apps and ledger services.
- Story safety today is the age and bedtime instructions given to the model. `services/content/content_safety.py` holds a filter, but only `story_routes_backup.py` uses it; the live story route does not.
- `main` is production. Nothing automated merges or pushes to it.

## Decisions deferred

- Which current models: settled in Phase 2 from the providers' current model lists and the owner's cost comfort.
- Whether a "night" is a UTC date or the user's local date: UTC until the owner asks for local time.
- Whether the root-level `test_*.py` scripts are kept, moved under `tests/` or deleted: settled when one of them gets in the way.
- Moving schema changes out of service startup into real migrations: not in this release.
