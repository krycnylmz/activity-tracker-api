from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, get_db
from app import models, schemas
from app import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Activity Tracker API")


@app.get("/")
def read_root():
    return {"message": "Activity Tracker API is running"}


#Activity Endpoints

@app.post("/activities", response_model=schemas.ActivityLogResponse)
def create_activity(activity: schemas.ActivityLogCreate, db: Session = Depends(get_db)):
    # TEMPORARY: hardcoded user_id until JWT auth is added
    new_activity = models.ActivityLog(**activity.model_dump(), user_id=1)
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)
    return new_activity

@app.get("/activities", response_model=list[schemas.ActivityLogResponse])
def list_activities(db: Session = Depends(get_db)):
    return db.query(models.ActivityLog).all()

@app.get("/activities/{activity_id}", response_model=schemas.ActivityLogResponse)
def get_activity(activity_id: int, db: Session = Depends(get_db)):
    activity = db.query(models.ActivityLog).filter(models.ActivityLog.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity

@app.delete("/activities/{activity_id}")
def delete_activity(activity_id: int, db: Session = Depends(get_db)):
    activity = db.query(models.ActivityLog).filter(models.ActivityLog.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    db.delete(activity)
    db.commit()
    return {"message": "Activity deleted"}

@app.put("/activities/{activity_id}", response_model=schemas.ActivityLogResponse)
def update_activity(activity_id: int, new_activity: schemas.ActivityLogCreate, db: Session = Depends(get_db)):
    activity = db.query(models.ActivityLog).filter(models.ActivityLog.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    # Assigning values version 1
    # These rows show the non aesthetic and hard way to assing values
    # activity.category = new_activity.category
    # activity.title = new_activity.title
    # activity.duration_minutes = new_activity.duration_minutes
    # activity.date = new_activity.date
    # activity.notes = new_activity.notes

    # Assigning values version 2
    # These rows show aesthetic and easy way to assign values
    # We'll move on this version
    for field_name, value in new_activity.model_dump().items():
        setattr(activity, field_name, value)
    
    db.commit()
    db.refresh(activity)
    return activity


# Auth Endpoints
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed_password = auth.hash_password(user.password)
    new_user = models.User(email=user.email,hashed_password=hashed_password)
    
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")   
     
    db.refresh(new_user)
    return new_user




