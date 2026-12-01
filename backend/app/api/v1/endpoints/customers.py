from typing import List

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.crud.customer import customer_crud
from app.models.user import User
from app.schemas import customer as schemas
from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=schemas.CustomerOut, status_code=201)
def create_customer(
    payload: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return customer_service.create_customer(db, payload)


@router.get("", response_model=List[schemas.CustomerOut])
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return customer_crud.get_multi(db, skip=skip, limit=limit)


@router.get("/{cust_id}", response_model=schemas.CustomerOut)
def get_customer(cust_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return customer_service.get_customer(db, cust_id)


@router.patch("/{cust_id}", response_model=schemas.CustomerOut)
def update_customer(
    cust_id: int,
    payload: schemas.CustomerUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return customer_service.update_customer(db, cust_id, payload)


@router.delete("/{cust_id}", status_code=204)
def delete_customer(cust_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    customer_service.delete_customer(db, cust_id)
    return Response(status_code=204)
