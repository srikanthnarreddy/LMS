from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.customer import Customer


class CRUDCustomer:
    def get(self, db: Session, cust_id: int) -> Optional[Customer]:
        return db.get(Customer, cust_id)

    def get_by_mobile(self, db: Session, mobile_no: int) -> Optional[Customer]:
        return db.query(Customer).filter(Customer.mobile_no == mobile_no).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[Customer]:
        return db.query(Customer).order_by(Customer.cust_id).offset(skip).limit(limit).all()

    def create(self, db: Session, data: dict) -> Customer:
        obj = Customer(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: Customer, data: dict) -> Customer:
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def remove(self, db: Session, obj: Customer) -> None:
        db.delete(obj)
        db.commit()


customer_crud = CRUDCustomer()
