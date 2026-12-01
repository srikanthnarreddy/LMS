from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.team import Team


class CRUDTeam:
    def get(self, db: Session, team_id: int) -> Optional[Team]:
        return db.get(Team, team_id)

    def get_by_name(self, db: Session, team_name: str) -> Optional[Team]:
        # Case-insensitive, so "Cards" and "cards" count as the same team.
        return db.query(Team).filter(func.lower(Team.team_name) == team_name.lower()).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[Team]:
        return db.query(Team).order_by(Team.team_id).offset(skip).limit(limit).all()

    def create(self, db: Session, data: dict) -> Team:
        obj = Team(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: Team, data: dict) -> Team:
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def remove(self, db: Session, obj: Team) -> None:
        db.delete(obj)
        db.commit()


team_crud = CRUDTeam()
