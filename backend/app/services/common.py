"""Helpers shared by the master-data services (customers, employees, roles, teams, ticket monitoring)."""
from typing import Callable, Mapping, Tuple, Type

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AppError, ConflictError
from app.db.base_class import Base


def ensure_references_exist(
    db: Session, data: Mapping, references: Mapping[str, Tuple[Type[Base], str]]
) -> None:
    """For each `field -> (Model, label)`, reject the request with a 400 if `data[field]`
    is set but no such row exists. Gives a clear error before the foreign key would."""
    for field, (model, label) in references.items():
        value = data.get(field)
        if value is not None and db.get(model, value) is None:
            raise AppError(f"{label} with id {value} does not exist.")


def delete_or_conflict(db: Session, remove: Callable[[], None], what: str) -> None:
    """Run a delete; if a foreign key (ON DELETE RESTRICT) blocks it, roll back and raise 409."""
    try:
        remove()
    except IntegrityError:
        db.rollback()
        raise ConflictError(
            f"This {what} is still referenced by other records. Reassign or delete those first."
        )
