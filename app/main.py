from fastapi import FastAPI

from app.database import Base, engine
from app.routers import activities, auth, categories

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Activity Tracker API")


@app.get("/")
def read_root():
    return {"message": "Activity Tracker API is running"}


app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(activities.router)
