from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.crud.customer import customer_crud
from app.models.customer import Customer
from app.services.common import delete_or_conflict
from app.schemas.customer import CustomerCreate, CustomerUpdate


def get_customer(db: Session, cust_id: int) -> Customer:
    customer = customer_crud.get(db, cust_id)
    if not customer:
        raise NotFoundError("Customer not found.")
    return customer


def _ensure_mobile_free(db: Session, mobile_no: int, exclude_id: Optional[int] = None) -> None:
    existing = customer_crud.get_by_mobile(db, mobile_no)
    if existing and existing.cust_id != exclude_id:
        raise ConflictError("A customer with this mobile number already exists.")


def create_customer(db: Session, payload: CustomerCreate) -> Customer:
    _ensure_mobile_free(db, payload.mobile_no)
    return customer_crud.create(db, payload.model_dump(exclude_none=True))


def update_customer(db: Session, cust_id: int, payload: CustomerUpdate) -> Customer:
    customer = get_customer(db, cust_id)
    data = payload.model_dump(exclude_unset=True)
    if data.get("mobile_no") is not None:
        _ensure_mobile_free(db, data["mobile_no"], exclude_id=cust_id)
    return customer_crud.update(db, customer, data)


def delete_customer(db: Session, cust_id: int) -> None:
    obj = get_customer(db, cust_id)
    delete_or_conflict(db, lambda: customer_crud.remove(db, obj), "customer")
