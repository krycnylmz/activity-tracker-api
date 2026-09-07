import json

from fastapi import APIRouter

from app import crud, models, schemas
from app.cache import redis_client, user_scoped_cache_key
from app.dependencies import CurrentUserDep, DBDep
from app.tasks import send_streak_report

router = APIRouter(prefix="/activities", tags=["activities"])


@router.post("/", response_model=schemas.ActivityLogResponse)
def create_activity(activity: schemas.ActivityLogCreate, db: DBDep, current_user: CurrentUserDep):
    crud.get_user_category(activity.category_id, current_user, db)
    new_activity = models.ActivityLog(**activity.model_dump(), user_id=current_user.id)
    db.add(new_activity)
    db.commit()
    redis_client.delete(user_scoped_cache_key("activities", current_user.id))
    db.refresh(new_activity)
    return new_activity


@router.get("/", response_model=list[schemas.ActivityLogResponse])
def list_activities(db: DBDep, current_user: CurrentUserDep):

    cache_key = user_scoped_cache_key("activities", current_user.id)
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    activities = (
        db.query(models.ActivityLog).filter(models.ActivityLog.user_id == current_user.id).all()
    )

    activities_data = [
        schemas.ActivityLogResponse.model_validate(act).model_dump(mode="json")
        for act in activities
    ]

    json_activities = json.dumps(activities_data)
    redis_client.set(
        cache_key, json_activities, ex=300
    )  # It will be automatically deleted 5 min later

    return activities


@router.get("/{activity_id}", response_model=schemas.ActivityLogResponse)
def get_activity(activity_id: int, db: DBDep, current_user: CurrentUserDep):
    return crud.get_user_activity(activity_id, current_user, db)


@router.delete("/{activity_id}")
def delete_activity(activity_id: int, db: DBDep, current_user: CurrentUserDep):
    activity = crud.get_user_activity(activity_id, current_user, db)
    db.delete(activity)
    db.commit()
    redis_client.delete(user_scoped_cache_key("activities", current_user.id))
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
    redis_client.delete(user_scoped_cache_key("activities", current_user.id))
    db.refresh(activity)
    return activity


@router.post("/streak-report")
def request_streak_report(current_user: CurrentUserDep):

    send_streak_report.delay(current_user.id)

    return {
        "status": "success",
        "message": "Your streak report is in progress and it will be sent to your email",
    }
