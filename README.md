# Activity Tracker API

![CI](https://github.com/krycnylmz/activity-tracker-api/actions/workflows/ci.yml/badge.svg)

## What this is

A REST API for tracking personal activities — such as running, coding, and studying skills — including how much time you spend on them and how consistently you do them.

## Planned features

- User registration and login (JWT authentication)
- CRUD operations for activity logs
- Consistency/streak tracking (e.g. how many days in a row)
- (Optional/stretch) MCP server integration, so LLMs like Claude can query activity data

## Tech stack

FastAPI, PostgreSQL, SQLAlchemy, Poetry, Docker, Redis, Celery, Resend, Alembic

## Status

Auth, CRUD for categories and activities, MCP integration, automated tests, linting/formatting, Docker setup, healthchecks, Redis-backed caching/rate limiting, Celery based background tasks (welcome email with Resend / with retry logic and idempotency), Alembic setup for migrations, an asynchronous streak tracking system, a GitHub push webhook receiver with HMAC signature verification, and OAuth login are completed

## Design Decisions

See [DESIGN_DECISIONS.md](./DESIGN_DECISIONS.md) for the reasoning behind key technical trade-offs made in this project.

## API Endpoints

**Auth**
- `POST /register` — Registers a new user with email, name and password
- `POST /login` — Logs in with email and password (sent as form data) and returns a JWT access token

**Categories**
- `POST /categories` — adds a new activity category
- `GET /categories` — Returns and lists all user's categories
- `PUT /categories/{id}`— Updates an existing user's category — requires the category id and the new values
- `DELETE /categories/{id}` — Deletes the user's category with the given id

**Activities**
- `POST /activities` — Adds a new activity
- `GET /activities` — Returns and lists all activities
- `GET /activities/{id}` — Returns a single activity by its id
- `PUT /activities/{id}` — Updates an existing activity — requires the activity id and the new values
- `DELETE /activities/{id}` — Deletes the activity with the given id
- `POST /activities/streak-report` — Sends a streak report as a email

## Caching & Rate Limiting

### Caching

A caching mechanism was added to the categories and activities endpoints. When a user requests either list, the result is cached. On subsequent requests, the cached version is returned instead of querying the database again, saving the server's resources. Categories are cached for 1 hour, activities for 5 minutes, reflecting how often each type of data typically changes.

### Rate Limiting

A rate limiting mechanism, implemented in the middleware, uses the token bucket algorithm to limit how many requests each user can make. Each bucket has a capacity of 12 tokens, and earns a new token every 5 seconds. If a user reaches the limit, the API returns a 429 status code. Another topic to consider in rate limiting is identifying who's making the request. Two identification methods are used: a token-based identifier for users who have logged in, and an IP-based identifier for users who haven't.

## Background Tasks

I implemented Celery to process background tasks using Redis as the broker (queue). When a user registers, they automatically receive a welcome email via Resend — this runs asynchronously, in the background, so the registration request doesn't wait for the email to be sent.

I implemented a retry mechanism for Celery to tackle transient failures. If the welcome email can't be sent because of a temporary error (like a network issue), Celery automatically retries the task, with the wait time increasing exponentially between attempts. 

I also added an idempotency check to prevent sending duplicate welcome emails.

Note: on Resend's free tier, emails can only be sent to your own registered email address, unless you verify a domain. Keep this in mind when testing registration with other email addresses.

send_streak_report sends an email showing the user's current and longest streaks, along with a 14-day activity overview. Even though this isn't strictly necessary for a project this size, I implemented it asynchronously as an investment in future scalability.

## GitHub OAuth Login

I implemented GET /auth/github/login and GET /auth/github/callback endpoints. When a user logs in using GitHub as an OAuth provider, the system checks whether the user already has an account. If not, a new account is automatically created. If the user already has an account with the same email, the system links the GitHub login to that existing account. At the end of the process, it returns a token that can be used the same way as a token from normal login.

## MCP Server

There is an MCP server in this project, so you can use this Activity Tracker API with your LLM tools such as Claude, Gemini, or Codex. Your LLM tool will be able to register a user, create a category, create an activity, list categories, list activities, update, or delete — just by typing your prompt.

Example prompt:
"I ran 5km this morning, add this to my activity tracker"

### How to run the MCP server

First, run the Activity Tracker API server, then run the MCP server with `poetry run python app/mcp_server.py`. Both servers must run at the same time, in different terminals.

You can test your MCP server with `npx @modelcontextprotocol/inspector` — it gives you a UI in your browser, so you can configure and connect to the server, then check the tools and try creating or listing something.

## Setup

1. Copy `.env.example` to `.env` and fill in your own values (generate `SECRET_KEY` with `python3 -c "import secrets; print(secrets.token_hex(32))"`)
2. If you want to run the test suite, create a separate test database (only needs to be done once):

```bash
docker exec -it activity-tracker-api-db-1 psql -U appuser -d activitydb -c "CREATE DATABASE activitydb_test;"
```

3. Run database migrations to set up the schema:

​```bash
poetry run alembic upgrade head
​```

### Option 1 — Run everything with Docker (recommended)

This starts both the database and the API together — no need to install Python or Poetry locally.

```bash
docker compose up --build
```

### Option 2 — Run the API locally (for development)

If you're actively developing the codebase, this is the better option — thanks to `--reload`, you'll see your changes immediately without restarting anything manually.

```bash
poetry install
docker compose up -d db redis
poetry run uvicorn app.main:app --reload
```
If you want background tasks (like the welcome email) to work in this mode, also run the Celery worker in a separate terminal:

```bash
poetry run celery -A app.celery_app worker --loglevel=info
```

## Webhook

I implemented a webhook into this project. When someone pushes a new commit to the GitHub repo, GitHub sends a POST request to this endpoint. It's not necessary for this project, but the usage of webhooks will be useful for future plans. The webhook only accepts requests that are coming from GitHub. To verify the sender, I use HMAC-SHA256 signature verification via the X-Hub-Signature-256 header.
The webhook returns 401 for requests that have an invalid or missing signature.
If you're a developer and want to test it, you should set up ngrok locally. When you run this API on your machine, it isn't reachable from the internet. With ngrok, you can tunnel your local address to a public URL.

## Manual Testing (Postman/Swagger)

A `postman_collection.json` file is added to the repository root, so you can import it into your Postman app. You should run the endpoints starting from register/login, because variables need to be filled — `token`, `category_id`, and `activity_id`.

Alternatively, you can use the `/docs` endpoint to test all endpoints with Swagger UI.

## Automated Testing (pytest)

This project has an automated test suite built with `pytest`, covering authentication, categories, and activities — including edge cases like invalid category references and cross-user access attempts (e.g. one user trying to access another user's activity).

Tests run against a **separate, isolated test database** (not your real data), and each test is wrapped in a transaction that's rolled back afterward, so tests never leave leftover data behind.

Run the full test suite with:

```bash
poetry run pytest tests/ -v
```

Also included: `black` (formatting) and `ruff` (linting), enforced automatically on every commit via `pre-commit`.