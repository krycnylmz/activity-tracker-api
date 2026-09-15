from fastapi import FastAPI

from app.database import Base, engine
from app.middleware import rate_limit_middleware
from app.routers import activities, auth, categories, github_auth, webhooks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Activity Tracker API")
app.middleware("http")(rate_limit_middleware)


@app.get("/")
def read_root():
    return {"message": "Activity Tracker API is running"}


app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(activities.router)
app.include_router(webhooks.router)
app.include_router(github_auth.router)
