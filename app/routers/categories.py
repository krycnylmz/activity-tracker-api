import json

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app import crud, models, schemas
from app.cache import redis_client, user_scoped_cache_key
from app.dependencies import CurrentUserDep, DBDep

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("/", response_model=schemas.CategoryResponse)
def create_category(category: schemas.CategoryCreate, db: DBDep, current_user: CurrentUserDep):
    new_category = models.Category(**category.model_dump(), user_id=current_user.id)
    db.add(new_category)
    try:
        db.commit()
        redis_client.delete(user_scoped_cache_key("categories", current_user.id))
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Category already registered"
        )
    db.refresh(new_category)
    return new_category


@router.get("/", response_model=list[schemas.CategoryResponse])
def list_categories(db: DBDep, current_user: CurrentUserDep):
    cache_key = user_scoped_cache_key("categories", current_user.id)
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    categories = db.query(models.Category).filter(models.Category.user_id == current_user.id).all()

    categories_data = [
        schemas.CategoryResponse.model_validate(cat).model_dump() for cat in categories
    ]
    json_categories = json.dumps(categories_data)
    redis_client.set(
        cache_key, json_categories, ex=3600
    )  # It will be deleted 1 hour later automatically

    return categories


@router.put("/{category_id}", response_model=schemas.CategoryResponse)
def update_category(
    category_id: int, new_category: schemas.CategoryCreate, db: DBDep, current_user: CurrentUserDep
):
    category = crud.get_user_category(category_id, current_user, db)
    for field_name, value in new_category.model_dump().items():
        setattr(category, field_name, value)
    db.commit()
    redis_client.delete(user_scoped_cache_key("categories", current_user.id))
    db.refresh(category)
    return category


@router.delete("/{category_id}")
def delete_category(category_id: int, db: DBDep, current_user: CurrentUserDep):
    category = crud.get_user_category(category_id, current_user, db)
    db.delete(category)
    db.commit()
    redis_client.delete(user_scoped_cache_key("categories", current_user.id))
    return {"message": "Category deleted"}
