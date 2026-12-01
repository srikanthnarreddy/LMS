from typing import List

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.crud.role import role_crud
from app.models.user import User
from app.schemas import role as schemas
from app.services import role_service

router = APIRouter(prefix="/roles", tags=["roles"])


@router.post("", response_model=schemas.RoleOut, status_code=201)
def create_role(
    payload: schemas.RoleCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return role_service.create_role(db, payload)


@router.get("", response_model=List[schemas.RoleOut])
def list_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return role_crud.get_multi(db, skip=skip, limit=limit)


@router.get("/{role_id}", response_model=schemas.RoleOut)
def get_role(role_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return role_service.get_role(db, role_id)


@router.patch("/{role_id}", response_model=schemas.RoleOut)
def update_role(
    role_id: int,
    payload: schemas.RoleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return role_service.update_role(db, role_id, payload)


@router.delete("/{role_id}", status_code=204)
def delete_role(role_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    role_service.delete_role(db, role_id)
    return Response(status_code=204)
