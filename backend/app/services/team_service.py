from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.crud.team import team_crud
from app.models.team import Team
from app.services.common import delete_or_conflict
from app.schemas.team import TeamCreate, TeamUpdate


def get_team(db: Session, team_id: int) -> Team:
    team = team_crud.get(db, team_id)
    if not team:
        raise NotFoundError("Team not found.")
    return team


def _ensure_name_free(db: Session, team_name: str, exclude_id: Optional[int] = None) -> None:
    existing = team_crud.get_by_name(db, team_name)
    if existing and existing.team_id != exclude_id:
        raise ConflictError(f"A team named '{existing.team_name}' already exists.")


def create_team(db: Session, payload: TeamCreate) -> Team:
    _ensure_name_free(db, payload.team_name)
    return team_crud.create(db, payload.model_dump())


def update_team(db: Session, team_id: int, payload: TeamUpdate) -> Team:
    team = get_team(db, team_id)
    _ensure_name_free(db, payload.team_name, exclude_id=team_id)
    return team_crud.update(db, team, payload.model_dump())


def delete_team(db: Session, team_id: int) -> None:
    obj = get_team(db, team_id)
    delete_or_conflict(db, lambda: team_crud.remove(db, obj), "team")
