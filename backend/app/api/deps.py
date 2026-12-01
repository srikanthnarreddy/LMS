import uuid

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.core.security import decode_access_token
from app.crud.base import CRUDBase
from app.db.session import get_db  # re-exported for convenience
from app.models.user import User, Role

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login", auto_error=False)

_user_crud = CRUDBase(User)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    if not token:
        raise AuthenticationError("Not authenticated.")
    try:
        payload = decode_access_token(token)
    except JWTError:
        raise AuthenticationError("Invalid or expired token.")

    user = _user_crud.get(db, uuid.UUID(payload["sub"]))
    if not user or not user.is_active:
        raise AuthenticationError("Invalid or expired token.")
    return user


def require_role(*roles: Role):
    def _check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise AuthorizationError("You do not have permission to perform this action.")
        return user
    return _check
