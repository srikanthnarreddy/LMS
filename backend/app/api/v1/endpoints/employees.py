from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.crud.employee import employee_crud
from app.models.user import User
from app.schemas import employee as schemas
from app.services import employee_service

router = APIRouter(prefix="/employees", tags=["employees"])


@router.post("", response_model=schemas.EmployeeOut, status_code=201)
def create_employee(
    payload: schemas.EmployeeCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return employee_service.create_employee(db, payload)


@router.get("", response_model=List[schemas.EmployeeOut])
def list_employees(
    team_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return employee_crud.get_multi(db, team_id=team_id, skip=skip, limit=limit)


@router.get("/{emp_id}", response_model=schemas.EmployeeOut)
def get_employee(emp_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return employee_service.get_employee(db, emp_id)


@router.patch("/{emp_id}", response_model=schemas.EmployeeOut)
def update_employee(
    emp_id: int,
    payload: schemas.EmployeeUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return employee_service.update_employee(db, emp_id, payload)


@router.delete("/{emp_id}", status_code=204)
def delete_employee(emp_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    employee_service.delete_employee(db, emp_id)
    return Response(status_code=204)
