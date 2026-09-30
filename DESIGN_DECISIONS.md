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

### Cache-Aside Pattern

I chose the cache-aside pattern because it makes it easier to keep the data consistent. When a user requests data, the cache is checked first. If there's no cached value, the data is retrieved from the database and written to the cache. If the user updates or deletes the data, the cache is cleared instead of updated — it gets automatically repopulated the next time it's read.

---

### Different TTLs per Resource

TTL (Time To Live) is an extra safety method for invalidation. Thanks to invalidation, the cached data is always up to date when the data has changed, but if there's an error in invalidation, TTL will work fine as a backup. I set different TTLs for activities and categories, based on how often they change.

---

### Token Bucket Rate Limiting

I implemented the token bucket algorithm instead of a simple time-based reset counter, because a reset counter has a burst problem — a user could send N requests right before the counter resets, then N more right after, doubling the effective rate in a short window. With token bucket, tokens refill continuously (up to a capacity of 12) instead of resetting all at once, which prevents this kind of burst abuse while still allowing some flexibility.

---

### Dual Identification for Rate Limiting

I implemented dual identification for rate limiting. For endpoints like register and login, the middleware identifies the requester by IP address, since there's no auth token yet — this helps prevent brute-force attacks. For logged-in users, the middleware uses the user_id from their JWT token instead. This is fairer than IP-based identification, because the same user might connect from different networks (home, work, mobile) with different IPs — using user_id keeps them under one consistent limit regardless of which network they're on.

---

### Idempotency for the Welcome Email Task

I implemented idempotency into the welcome email process, because Celery guarantees at least once delivery, not exactly once. Even though a user can only register once, the email task could be triggered more than once. A retry can happen after a partial failure. As a result, I added an idempotency check with a "welcome_email_sent" flag on the user's table. The welcome email will only be sent once, no matter how many times the task is triggered.


---

### Alembic for Database Migrations

I implemented Alembic because whenever I wanted to make some changes in the database, I always needed to drop the tables. As a result, I was losing my data. With Alembic, I can now add new columns to the database without losing existing data.

---

### Asynchronous Streak Report (Celery Practice + Future Scalability)

I implemented send streak report as an asynchronous process, even though it's not strictly necessary for this small app. I did this to reinforce my use of Celery, and to prepare for a growing number of users. In the future, with lots of users and their activities, calculating streaks synchronously could slow down the API.

---

### HMAC Timing-Safe Comparison for Webhook Verification

I implemented the webhook using the HMAC hashing algorithm, and I used hmac.compare_digest to compare the hashed strings instead of ==. If you use == on two strings that don't match, it returns False at the first wrong character. This means someone could measure that timing difference to guess the string character by character. To sum up, I used hmac.compare_digest to prevent this timing attack risk.

---

### Volume Mounts + --reload for Faster Local Development

I added --reload and a volume mount to the api service in docker-compose, because previously, every time I changed the codebase, I had to rebuild the entire container which started to slow down my development speed. Now, the API container reloads automatically after every code change. I also added a volume mount to the worker service, so code changes are reflected there too. However, it still needs a manual restart for Celery(docker compose restart worker) because Celery doesn't support hot reloading.

---

### Merging OAuth Accounts by Email

I preferred to combine accounts with the same email address into one for all auth providers, instead of writing a new specialized auth system. Because every user has an email address, and most of the time they use the same one across providers, I don't need to treat them as separate accounts.

---

### Issuing Our Own JWT Instead of Using GitHub's Token

I implemented GitHub OAuth without relying on their opaque token for each authentication, because I didn't want the system to depend on GitHub. If I used GitHub's token to verify the user each time, the system would have to send a request to GitHub on every call. Now, the system uses its own token to verify the user, so it doesn't have to make a request to GitHub. This gives the system more reliability and consistency.

---

### GHCR Instead of Docker Hub

I decided to use GHCR for registering the image instead of Docker Hub, because I don't want to deal with extra setup, and it's the simplest way to register and build an image. This way, in the future, cloud services can easily pull this image from GitHub.

---

### Multi-Tagging Strategy for Docker Images

I preferred to use a multi-tagging strategy for the images. The first one is `:latest`, and it always points to the latest build. The other one is the commit SHA, which is generated for every build and keeps previous versions of the image, so we can always roll back to a previous version if needed.

---