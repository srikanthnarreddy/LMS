from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.employee import Employee


class CRUDEmployee:
    def get(self, db: Session, emp_id: int) -> Optional[Employee]:
        return db.get(Employee, emp_id)

    def get_by_mobile(self, db: Session, mobile_no: int) -> Optional[Employee]:
        return db.query(Employee).filter(Employee.mobile_no == mobile_no).first()

    def get_multi(
        self, db: Session, *, team_id: Optional[int] = None, skip: int = 0, limit: int = 100
    ) -> List[Employee]:
        query = db.query(Employee)
        if team_id is not None:
            query = query.filter(Employee.team_id == team_id)
        return query.order_by(Employee.emp_id).offset(skip).limit(limit).all()

    def create(self, db: Session, data: dict) -> Employee:
        obj = Employee(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: Employee, data: dict) -> Employee:
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def remove(self, db: Session, obj: Employee) -> None:
        # Direct reports keep working: their emp_manager is cleared.
        db.query(Employee).filter(Employee.emp_manager == obj.emp_id).update({Employee.emp_manager: None})
        db.delete(obj)
        db.commit()


employee_crud = CRUDEmployee()
