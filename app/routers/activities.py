from fastapi import APIRouter

from app import crud, models, schemas
from app.dependencies import CurrentUserDep, DBDep

router = APIRouter(prefix="/activities", tags=["activities"])


@router.post("/", response_model=schemas.ActivityLogResponse)
def create_activity(activity: schemas.ActivityLogCreate, db: DBDep, current_user: CurrentUserDep):
    crud.get_user_category(activity.category_id, current_user, db)
    new_activity = models.ActivityLog(**activity.model_dump(), user_id=current_user.id)
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)
    return new_activity


@router.get("/", response_model=list[schemas.ActivityLogResponse])
def list_activities(db: DBDep, current_user: CurrentUserDep):
    return db.query(models.ActivityLog).filter(models.ActivityLog.user_id == current_user.id).all()


@router.get("/{activity_id}", response_model=schemas.ActivityLogResponse)
def get_activity(activity_id: int, db: DBDep, current_user: CurrentUserDep):
    return crud.get_user_activity(activity_id, current_user, db)


@router.delete("/{activity_id}")
def delete_activity(activity_id: int, db: DBDep, current_user: CurrentUserDep):
    activity = crud.get_user_activity(activity_id, current_user, db)
    db.delete(activity)
    db.commit()
    return {"message": "Activity deleted"}


@router.put("/{activity_id}", response_model=schemas.ActivityLogResponse)
def update_activity(
    activity_id: int,
    new_activity: schemas.ActivityLogCreate,
    db: DBDep,
    current_user: CurrentUserDep,
):
    activity = crud.get_user_activity(activity_id, current_user, db)
    crud.get_user_category(new_activity.category_id, current_user, db)
    for field_name, value in new_activity.model_dump().items():
        setattr(activity, field_name, value)
    db.commit()
    db.refresh(activity)
    return activity
