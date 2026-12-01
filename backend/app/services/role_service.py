from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.crud.role import role_crud
from app.models.role import RoleRecord
from app.services.common import delete_or_conflict
from app.schemas.role import RoleCreate, RoleUpdate


def get_role(db: Session, role_id: int) -> RoleRecord:
    role = role_crud.get(db, role_id)
    if not role:
        raise NotFoundError("Role not found.")
    return role


def _ensure_name_free(db: Session, role_name: str, exclude_id: Optional[int] = None) -> None:
    existing = role_crud.get_by_name(db, role_name)
    if existing and existing.role_id != exclude_id:
        raise ConflictError(f"A role named '{existing.role_name}' already exists.")


def create_role(db: Session, payload: RoleCreate) -> RoleRecord:
    _ensure_name_free(db, payload.role_name)
    return role_crud.create(db, payload.model_dump())


def update_role(db: Session, role_id: int, payload: RoleUpdate) -> RoleRecord:
    role = get_role(db, role_id)
    _ensure_name_free(db, payload.role_name, exclude_id=role_id)
    return role_crud.update(db, role, payload.model_dump())


def delete_role(db: Session, role_id: int) -> None:
    obj = get_role(db, role_id)
    delete_or_conflict(db, lambda: role_crud.remove(db, obj), "role")
