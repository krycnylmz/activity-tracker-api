from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app import models
from app.auth import get_current_user
from app.database import get_db

DBDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[models.User, Depends(get_current_user)]
