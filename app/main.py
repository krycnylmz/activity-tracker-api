from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, get_db
from app.dependencies import DBDep, CurrentUserDep
from app import models, schemas, auth, crud

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Activity Tracker API")


@app.get("/")
def read_root():
    return {"message": "Activity Tracker API is running"}


@app.post("/categories", response_model=schemas.CategoryResponse)
def create_category(
    category: schemas.CategoryCreate,
    db: DBDep,
    current_user: CurrentUserDep
    ):
    new_category = models.Category(**category.model_dump(), user_id=current_user.id)
    
    db.add(new_category)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category already registered")  
    
    db.refresh(new_category)
    return new_category


@app.get("/categories", response_model=list[schemas.CategoryResponse])
def list_categories(db: DBDep, current_user: CurrentUserDep):
    # list_activities'teki kaliba bak
    categories = db.query(models.Category).filter(models.Category.user_id == current_user.id).all()
    return categories

@app.put("/categories/{category_id}", response_model=schemas.CategoryResponse)
def update_category(
    category_id: int, 
    new_category: schemas.CategoryCreate, 
    db: DBDep,
    current_user: CurrentUserDep
    ):
    category = crud.get_user_category(category_id, current_user, db)

    for field_name, value in new_category.model_dump().items():
        setattr(category, field_name, value)
    
    db.commit()
    db.refresh(category)
    return category

@app.delete("/categories/{category_id}")
def delete_category(
    category_id: int, db: DBDep,
    current_user: CurrentUserDep
    ):
    category = crud.get_user_category(category_id, current_user, db)

    db.delete(category)
    db.commit()
    return {"message": "Category deleted"}


#Activity Endpoints

@app.post("/activities", response_model=schemas.ActivityLogResponse)
def create_activity(
    activity: schemas.ActivityLogCreate, 
    db: DBDep,
    current_user: CurrentUserDep
    ):
    category = crud.get_user_category(activity.category_id, current_user, db)


    new_activity = models.ActivityLog(**activity.model_dump(), user_id=current_user.id)
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)
    return new_activity

@app.get("/activities", response_model=list[schemas.ActivityLogResponse])
def list_activities(
    db: DBDep,
    current_user: CurrentUserDep
    ):
    activities = db.query(models.ActivityLog).filter(models.ActivityLog.user_id == current_user.id).all()
    return activities

@app.get("/activities/{activity_id}", response_model=schemas.ActivityLogResponse)
def get_activity(
    activity_id: int, 
    db: DBDep,
    current_user: CurrentUserDep
    ):
    return crud.get_user_activity(activity_id, current_user, db)

@app.delete("/activities/{activity_id}")
def delete_activity(
    activity_id: int, db: DBDep,
    current_user: CurrentUserDep
    ):
    activity = crud.get_user_activity(activity_id, current_user, db)
    db.delete(activity)
    db.commit()
    return {"message": "Activity deleted"}

@app.put("/activities/{activity_id}", response_model=schemas.ActivityLogResponse)
def update_activity(
    activity_id: int, 
    new_activity: schemas.ActivityLogCreate, 
    db: DBDep,
    current_user: CurrentUserDep
    ):
    activity = crud.get_user_activity(activity_id, current_user, db)
    
    # Assigning values version 1
    # These rows show the non aesthetic and hard way to assing values
    # activity.category = new_activity.category
    # activity.title = new_activity.title
    # activity.duration_minutes = new_activity.duration_minutes
    # activity.date = new_activity.date
    # activity.notes = new_activity.notes

    category = crud.get_user_category(new_activity.category_id, current_user, db)
    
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

@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user_email = form_data.username

    user = db.query(models.User).filter(models.User.email == user_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
        
    is_valid_pass = auth.verify_password(form_data.password, user.hashed_password)
    if not is_valid_pass:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    
    token = auth.create_access_token({"user_id": user.id})
    return schemas.Token(access_token=token, token_type="bearer")



