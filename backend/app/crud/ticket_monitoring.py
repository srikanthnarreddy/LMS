from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.ticket_monitoring import TicketMonitoring


class CRUDTicketMonitoring:
    def get(self, db: Session, tm_id: int) -> Optional[TicketMonitoring]:
        return db.get(TicketMonitoring, tm_id)

    def get_multi(
        self,
        db: Session,
        *,
        case_id: Optional[str] = None,
        customer_id: Optional[int] = None,
        team_id: Optional[int] = None,
        handler_id: Optional[int] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[TicketMonitoring]:
        query = db.query(TicketMonitoring)
        filters = {
            TicketMonitoring.case_id: case_id,
            TicketMonitoring.customer_id: customer_id,
            TicketMonitoring.team_id: team_id,
            TicketMonitoring.handler_id: handler_id,
            TicketMonitoring.status: status,
        }
        for column, value in filters.items():
            if value is not None:
                query = query.filter(column == value)
        return query.order_by(TicketMonitoring.tm_id).offset(skip).limit(limit).all()

    def create(self, db: Session, data: dict) -> TicketMonitoring:
        obj = TicketMonitoring(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: TicketMonitoring, data: dict) -> TicketMonitoring:
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def remove(self, db: Session, obj: TicketMonitoring) -> None:
        db.delete(obj)
        db.commit()


ticket_monitoring_crud = CRUDTicketMonitoring()
