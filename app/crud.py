from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import models


# Category
def get_user_category(category_id: int, current_user: models.User, db: Session) -> models.Category:
    category = (
        db.query(models.Category)
        .filter(models.Category.id == category_id, models.Category.user_id == current_user.id)
        .first()
    )
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


# Activity
def get_user_activity(
    activity_id: int, current_user: models.User, db: Session
) -> models.ActivityLog:
    activity = (
        db.query(models.ActivityLog)
        .filter(models.ActivityLog.id == activity_id, models.ActivityLog.user_id == current_user.id)
        .first()
    )
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity
