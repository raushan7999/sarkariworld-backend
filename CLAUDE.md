# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

FastAPI + async SQLAlchemy (asyncmy) service for the Sarkari World website, admin console and Android app. It replaced a retired Node/Express service and runs on MySQL 8.4. Python 3.14, managed with `uv`.

## Commands

```bash
uv sync                                   # install (dev group included)
uv run uvicorn src.main:app --reload      # dev server on 127.0.0.1:8000
pm2 start ecosystem.config.cjs            # production: 127.0.0.1:7700, 4 workers

uv run pytest                             # full suite
uv run pytest tests/integration           # DB-backed tests only
uv run pytest tests/test_utils.py::test_name   # one test
uv run ruff check . && uv run ruff format .
uv run mypy src                           # strict, pydantic plugin
```

`run.sh` is currently a notes file, not a dispatcher: the README's `./run.sh dev|prod|start|status|logs|restart|kill` subcommands don't exist in it. Use the commands above.

Tests under `tests/integration/` skip themselves when `DATABASE_URL` can't be reached. When it can, they run against a real developer database: they read existing rows (for example the first admin user) and must clean up everything they write. Don't add fixtures that seed data or leave it behind. pytest uses one session-wide event loop because the engine's pool is created at import and its asyncmy connections belong to the loop that opened them. Don't switch to a loop per test.

## Architecture

- **Layering:** routers handle HTTP and validation, `services/` does all database access, and `schemas/` defines the wire contract. Routers never query the database directly, and services never serialise.
- **App factory:** `src/main.py:create_app()` builds the app, so tests call it to get a fresh one. `api_router` is mounted under `API_V1_PREFIX` (`/v1`). It's mounted a second time under `LEGACY_API_PREFIX` (`/api/v1`) with `include_in_schema=False`, so browser bundles built before the cutover keep working.
- **Route order matters:** `routers/v1/__init__.py` includes `public.router` last because its `/{category}` catch-all would shadow any literal prefix declared after it. For the same reason, article detail lives at `/article/{slug}` and not at a bare `/{slug}`. A new single-segment public route (like `/sitemap`) has to be declared before `/{category}` inside `public.py`.
- **Auth (`src/dependencies.py`):** `current_user` never raises. It resolves an API key first (`X-API-Key: sw_…` or `Bearer sw_…`), then a session JWT (Bearer header, then cookie), and otherwise returns anonymous. Guards produce the 401/403: `require_auth`, `require_role(...)`, and `require_manage` (staff only; DELETE is admin only). `require_manage` is attached once on the `/admin` router, so every admin route inherits it. The role is re-read from the database on every request, so a demotion also kills that user's API key immediately.
- **Errors:** raise the `AppError` subclasses in `src/exceptions.py` (`NotFoundError`, `ConflictError`, …). Every error, including Pydantic and Starlette ones, leaves the app as `{"error": {code, message, request_id, details?}}`. Successful responses return the resource directly, with no `{ok: true}` wrapper (unlike the Node service).
- **Article writes:** there are two validation layers. Pydantic schemas use `extra="forbid"`. Then `services/article_writes.py:build_article_data()` allow-lists and normalises each field (markdown rendering, HTML sanitising with nh3, URL and cover normalisation). The admin editor and `POST /v1/admin/publish/articles` share this function. Never build an `Article` from a spread request body. Partial updates only emit keys that are present in the request.
- **Middleware:** `RequestContextMiddleware` is added last so it's the outermost layer and binds `request_id`/method/path before anything logs. `CsrfMiddleware` checks Origin (falling back to Referer) only on unsafe methods that carry the session cookie. API-key and mobile callers are exempt.
- **Logging:** all output is JSON through structlog, including uvicorn and SQLAlchemy. Use `get_logger(__name__)` and log event-name strings with kwargs, e.g. `logger.info("job_created", job_id=42)`.

## Database

- This service owns the DDL. The live schema is `migrations/mysql/0000_initial_schema.sql` (MySQL 8.4). Table names are PascalCase and case-sensitive, and enums are inline `ENUM` columns. Models map onto existing tables, and SQLAlchemy never creates them.
- `migrations/mysql/0001_portal_redesign.sql` adds job facts, tracker stages, site settings, sponsors, mistake reports and notifications; `0002_backfill_job_facts.sql` fills the facts for older articles. Both must be applied, in order, before this build is deployed.
- "Live" means published **and** `published_at` not in the future (`_live()` in `services/articles.py`). Every public query must use it, or scheduled articles leak.
- The public calendar and "closing this week" cover `EXAM_CATEGORY_SLUGS` only; the console calendar covers everything.
- There is no migration runner. Add each schema change as a new numbered file in `migrations/mysql/`, and take a `mysqldump` before applying it to production.
- The database also holds crawler tables that sibling apps use and this API doesn't read. Don't change or drop them.
- **IST everywhere:** connections are pinned to `Asia/Kolkata` (`DB_TIMEZONE`). Stored timestamps are naive and IST-relative, and they serialise as `+05:30`, never `Z`.
- Each uvicorn worker has its own pool, so total connections are `WORKERS × (DB_POOL_SIZE + DB_MAX_OVERFLOW)` (60 by default with 4 workers). PM2 runs one process and uvicorn forks the workers. Don't let both fork.

## Comments

Any comment that runs past one line must be a block comment, not a stack of single-line comments:

- **Python:** a triple-quoted string at statement level, with the text starting on the opening `"""` line and the closing `"""` on its own line, like the repo's docstrings. Keep `#` where a string can't go: inside brackets (call arguments, dict/list literals), and as the first statement of a function or class that has no docstring, because the string would become its docstring. For route functions and Pydantic models, that docstring ends up in the OpenAPI document.
- **SQL and JS:** `/* … */`, with each line prefixed by ` * `.
- **Shell, TOML and `.env`:** these have no block-comment syntax, so `#` lines stay.

## Config

Settings are loaded by pydantic-settings from `.env` (`src/config/settings.py`). `ENVIRONMENT=production` refuses to boot if `SESSION_SECRET` is shorter than 32 characters. Sign-in is Google only (`POST /v1/auth/{provider}` 404s for any other provider). Rate limiting is deliberately left to the reverse proxy (a Cloudflare tunnel in production).
