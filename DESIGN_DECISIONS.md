# Design Decisions

This document explains key technical trade-offs and decisions made while building this project — the reasoning behind them, not just the implementation details.

---

### Composite Unique Constraint (Per-User Category Names)

Category names needed to be unique, so I first used `unique=True`. I noticed that this affected all users — no two users could use the same category name at the same time. To solve this, I chose to use a composite unique constraint with the user id: `UniqueConstraint("user_id", "name")`. Now, different users can use the same category name, but the same user can't use the same name twice.

---

### Nested vs Flat API Response

I used a flat API response because embedding the full category object in every activity would repeat the same data over and over, especially when a user has many activities in the same category. As a result, the client needs to cache the category list separately to match category ids with their names.

---

### OAuth2 Form Data vs JSON Login

I used OAuth2 form data for the login endpoint instead of JSON, because FastAPI's `OAuth2PasswordRequestForm` follows the OAuth2 standard, which requires form data. Thanks to this, we could use the Swagger "Authorize" button on the `/docs` endpoint.

---

### Email Enumeration Prevention

I returned the same error message for both a wrong email and a wrong password, because I wanted to prevent email enumeration attacks. This way, an attacker can't tell whether the email exists in the system or the password was just incorrect.

---

### PostgreSQL Sequence Gaps

After a few failed insert attempts, you can see gaps in the record ids — this is because of PostgreSQL sequence behavior. When a user wants to add a record, the sequence returns an id and increments its counter, and the record uses that id. But sometimes the insert violates a constraint and gets rolled back. The sequence doesn't roll back with it, so that id is lost forever. This design allows different users to insert records at the same time, without waiting for each other's transactions.

---

### PUT vs PATCH

I only used the PUT method in this project instead of adding PATCH, because PUT requires all fields to be sent, which matches REST conventions for fully replacing a resource. I didn't implement PATCH because partial updates weren't needed for this project's scope.

---

### FastAPI APIRouter — Project Organization

I chose to keep routes separate from `main.py`. Although this is a small project, I didn't want to pile everything into one file. I wrote `auth.py`, `categories.py`, and `activities.py` inside the `app/routers/` folder, then included them in `main.py` with `include_router()`. This way, `main.py` stays short and only handles wiring the routers together.

---