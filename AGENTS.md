# fairydust

The backend for a bedtime story app: Python services on Postgres and Redis, deployed to Railway.

- What we're building and why: `PRD.md`
- What's in and out of scope: `direction.md`
- Stack, how it runs, and the shape: `architecture.md`
- Conventions every change follows: `engineering.md`
- Deployment detail and admin screen steps: `CLAUDE.md`

Quick commands:
- `pip install -r requirements-test.txt -r services/content/requirements.txt` then `docker-compose up`
- `pytest` must pass before any pull request.
- Pull requests target `develop`. Never `main`.
