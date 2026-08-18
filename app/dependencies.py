from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app import models

DBDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[models.User, Depends(get_current_user)]
