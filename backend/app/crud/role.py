from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.role import RoleRecord


class CRUDRole:
    def get(self, db: Session, role_id: int) -> Optional[RoleRecord]:
        return db.get(RoleRecord, role_id)

    def get_by_name(self, db: Session, role_name: str) -> Optional[RoleRecord]:
        # Case-insensitive, so "Manager" and "manager" count as the same role.
        return db.query(RoleRecord).filter(func.lower(RoleRecord.role_name) == role_name.lower()).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[RoleRecord]:
        return db.query(RoleRecord).order_by(RoleRecord.role_id).offset(skip).limit(limit).all()

    def create(self, db: Session, data: dict) -> RoleRecord:
        obj = RoleRecord(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: RoleRecord, data: dict) -> RoleRecord:
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def remove(self, db: Session, obj: RoleRecord) -> None:
        db.delete(obj)
        db.commit()


role_crud = CRUDRole()
