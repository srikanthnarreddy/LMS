from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.crud.employee import employee_crud
from app.models.employee import Employee
from app.models.role import RoleRecord
from app.models.team import Team
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.common import delete_or_conflict, ensure_references_exist

_REFERENCES = {
    "team_id": (Team, "Team"),
    "emp_role": (RoleRecord, "Role"),
}


def get_employee(db: Session, emp_id: int) -> Employee:
    employee = employee_crud.get(db, emp_id)
    if not employee:
        raise NotFoundError("Employee not found.")
    return employee


def _ensure_mobile_free(db: Session, mobile_no: int, exclude_id: Optional[int] = None) -> None:
    existing = employee_crud.get_by_mobile(db, mobile_no)
    if existing and existing.emp_id != exclude_id:
        raise ConflictError("An employee with this mobile number already exists.")


def _ensure_valid_manager(db: Session, manager_id: int, emp_id: Optional[int] = None) -> None:
    if manager_id == emp_id:
        raise AppError("An employee cannot be their own manager.")
    if not employee_crud.get(db, manager_id):
        raise AppError(f"Manager with emp_id {manager_id} does not exist.")


def create_employee(db: Session, payload: EmployeeCreate) -> Employee:
    data = payload.model_dump()
    _ensure_mobile_free(db, payload.mobile_no)
    ensure_references_exist(db, data, _REFERENCES)
    if payload.emp_manager is not None:
        _ensure_valid_manager(db, payload.emp_manager)
    return employee_crud.create(db, data)


def update_employee(db: Session, emp_id: int, payload: EmployeeUpdate) -> Employee:
    employee = get_employee(db, emp_id)
    data = payload.model_dump(exclude_unset=True)
    if data.get("mobile_no") is not None:
        _ensure_mobile_free(db, data["mobile_no"], exclude_id=emp_id)
    ensure_references_exist(db, data, _REFERENCES)
    if data.get("emp_manager") is not None:
        _ensure_valid_manager(db, data["emp_manager"], emp_id=emp_id)
    return employee_crud.update(db, employee, data)


def delete_employee(db: Session, emp_id: int) -> None:
    # Direct reports have emp_manager cleared; if the employee is a handler on
    # ticket monitoring entries, the delete is blocked (409) and nothing changes.
    obj = get_employee(db, emp_id)
    delete_or_conflict(db, lambda: employee_crud.remove(db, obj), "employee")
