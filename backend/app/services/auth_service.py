from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import verify_password, create_access_token
from app.crud.user import user_crud
from app.models.user import User


def authenticate_user(db: Session, username: str, password: str) -> User:
    user = user_crud.get_by_username(db, username)
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        raise AuthenticationError("Username or password is incorrect.")
    return user


def issue_token(user: User) -> str:
    return create_access_token(
        subject=str(user.id),
        extra_claims={"role": user.role.value, "team": user.team.value if user.team else None},
    )
