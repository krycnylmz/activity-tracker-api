# Activity Tracker API

## What this is

A REST API for tracking personal activities — such as running, coding, and studying skills — including how much time you spend on them and how consistently you do them.

## Planned features

- User registration and login (JWT authentication)
- CRUD operations for activity logs
- Consistency/streak tracking (e.g. how many days in a row)
- (Optional/stretch) MCP server integration, so LLMs like Claude can query activity data

## Tech stack

FastAPI, PostgreSQL, SQLAlchemy, Poetry, Docker

## Status

🚧 In progress — Day 4/6 (JWT authentication complete — all activity endpoints are now user-scoped: each user only sees and manages their own activities)

## API Endpoints

**Auth**
- `POST /register` — Registers a new user with email and password
- `POST /login` — Logs in with email and password (sent as form data) and returns a JWT access token

**Activities**
- `POST /activities` — Adds a new activity
- `GET /activities` — Returns and lists all activities
- `GET /activities/{id}` — Returns a single activity by its id
- `PUT /activities/{id}` — Updates an existing activity — requires the activity id and the new values
- `DELETE /activities/{id}` — Deletes the activity with the given id

## Setup

```bash
poetry install
docker compose up -d
poetry run uvicorn app.main:app --reload
```

