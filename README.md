# The Grace on Mission Project

A responsive ministry website template, prepared as source code only. Nothing has been deployed, no GitHub repository has been created, and no external messages are sent by the application.

## Three-tier architecture

| Tier | Implementation | Responsibility |
| --- | --- | --- |
| Presentation | Semantic HTML, CSS, JavaScript served by Nginx | Home page, color portrait, reflections, collection, contact form |
| Application | Python 3.12, FastAPI | Validate requests, check consent and origin, limit submissions, persist messages |
| Data | PostgreSQL 17 | Private contact, prayer and collection inquiries |

Browser → Nginx (`localhost:8080`) → FastAPI (`api:8000`) → PostgreSQL (`db:5432`). The frontend container does not join the database network. The API and database have no host-published ports. Docker Compose starts the actual three-tier stack; the optional SQLite path is only for lightweight development and automated tests.

## Local setup

Install Docker Engine or Docker Desktop with Compose v2. From this folder:

```sh
cp .env.example .env
# Edit .env: replace the sample password with a long random hex password.
docker compose up --build
```

Open http://localhost:8080. `PUBLIC_ORIGIN` must match the browser origin exactly; visiting through `127.0.0.1` instead of `localhost` requires updating it and recreating the API container. The first startup initializes the contact table. Submitted forms persist in the named PostgreSQL volume across restarts.

```sh
docker compose ps
docker compose logs --tail=100 api
docker compose down
```

`docker compose down` preserves stored messages. The application stores messages only; it does not email them. Review privately with your own database client or:

```sh
docker compose exec db psql -U grace -d grace
# In psql:
SELECT id, name, email, topic, created_at FROM contacts ORDER BY created_at DESC;
```

Do not add a public endpoint to list these messages. For an approved deletion request, use a parameterized query in an authenticated database tool after verifying the requester. Put a retention process in place before public use.

## Frontend-only preview

```sh
python3 -m http.server 8080 --directory frontend
```

The full design, filters, reading dialogs, navigation and collection inquiry selection work in this preview. Form submissions require the API and therefore show an error here; use Compose to test real persistence. No fake success is shown when storage is unavailable.

## Development and checks

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements-dev.txt
node --check frontend/app.js
cd backend
python -m unittest discover -s tests -v
```

The API unit tests use temporary SQLite databases and verify validation, origin checks, honeypot handling, rate limiting, parameterized storage and private read boundaries. To run the PostgreSQL integration test, set `TEST_DATABASE_URL` to an **isolated test PostgreSQL database**; it initializes the table and inserts one test inquiry. Never point that test at a production database.

For a no-Docker API smoke test, from `backend` run `uvicorn app:app --port 8000` (SQLite fallback). This tests the API only; it does not reproduce the three-tier container networking or Nginx proxy.

## Editing the site

- `frontend/index.html`: page structure, founder introduction, ministry copy, navigation and contact fields.
- `frontend/styles.css`: navy `#0a2342`, warm walnut accents, responsive layouts and focus states. Fonts use local Georgia and Arial with no external font services.
- `frontend/app.js`: the three draft reflections, filters, accessible reading dialogs, contact interaction. The opening reflections are template copy, not claims of previously published sermons.
- `frontend/assets`: actual supplied color portrait, supplied wordmark, Psalm 23 mug scene and generated apparel image. The portrait is used directly without changing facial features. Generated Bible text is illustrative; the web reflection itself contains accurate KJV excerpts.
- `backend/app.py`: validation, HTTP behavior and application boundaries.
- `backend/storage.py`: persistence adapter and initial schema.
- `compose.yaml`, `infra/nginx.conf`: local service boundaries and reverse proxy.

Products are explicitly concepts with inquiry buttons; there is no fake shop, checkout or invented pricing. No donation payments, video library, accounts, email service or CMS are configured. To add those later, add real providers and appropriate application routes.

## Before your own deployment

1. Replace draft copy as desired and confirm all portrait, logo and product assets.
2. Complete privacy disclosures with your contact details and retention period. Keep prayer requests private.
3. Set a strong PostgreSQL password and your exact HTTPS `PUBLIC_ORIGIN` using your deployment secret manager; never commit `.env`.
4. Add TLS termination at your own load balancer or ingress. Compose binds only localhost by default; intentionally configure routing for your host.
5. Back up PostgreSQL and test restoring it. Use a restricted application database role in production; the local Compose user initializes the schema and is intentionally a development convenience.
6. For multiple API instances, replace the in-process rate limiter with a shared store. The API currently uses one worker. Compose sets `TRUST_PROXY=true` only because the API has no public port and Nginx overwrites `X-Forwarded-For`. Never expose that API directly with this setting; disable it or restrict access to your trusted proxy. Nginx also limits requests by client IP.
7. Move schema changes into migrations as the project evolves. The initial schema only creates missing tables; it does not upgrade existing columns.
8. Lock transitive Python dependencies and pin container digests in your own CI policy. Run the provided tests and the PostgreSQL integration test in CI before releasing.

## GitHub

The folder is ready for your own repository. After creating an empty GitHub repository:

```sh
git init
git add .
git commit -m "Initial Grace on Mission three-tier website template"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Review the files before committing. No credentials or runtime data are included in the source archive. Asset provenance and verification results are in `HANDOFF.md`.
