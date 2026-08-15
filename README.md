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

🚧 In progress — Day 2/6 (Poetry + FastAPI setup and PostgreSQL via Docker are done, currently working on SQLAlchemy models)



## Setup

```bash
poetry install
docker compose up -d
poetry run uvicorn app.main:app --reload
```

