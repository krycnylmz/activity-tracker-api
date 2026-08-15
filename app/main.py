from fastapi import FastAPI

app = FastAPI(title="Activity Tracker API")


@app.get("/")
def read_root():
    return {"message": "Activity Tracker API is running"}
