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

🚧 In progress — Day 5/6 (Categories, Postman collection, and route organization (APIRouter) complete — MCP integration and final architecture notes pending)

## API Endpoints

**Auth**
- `POST /register` — Registers a new user with email and password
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

## Setup

```bash
poetry install
docker compose up -d
poetry run uvicorn app.main:app --reload
```

## API Testing

A `postman_collection.json` file is added to the repository root, so you can import it into your Postman app. You should run the endpoints starting from register/login, because variables need to be filled — `token`, `category_id`, and `activity_id`.

Alternatively, you can use the `/docs` endpoint to test all endpoints with Swagger UI.