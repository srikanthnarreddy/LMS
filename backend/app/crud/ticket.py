import uuid
from typing import Optional, List

from sqlalchemy.orm import Session, joinedload

from app.crud.base import CRUDBase
from app.models.ticket import Ticket, TicketHistory, TicketStatus
from app.models.user import ProductType


class CRUDTicket(CRUDBase[Ticket]):
    def get(self, db: Session, id: uuid.UUID) -> Optional[Ticket]:
        return (
            db.query(Ticket)
            .options(joinedload(Ticket.history))
            .filter(Ticket.id == id)
            .first()
        )

    def count(self, db: Session) -> int:
        return db.query(Ticket).count()

    def list_filtered(
        self, db: Session, *, team: Optional[ProductType] = None,
        status: Optional[TicketStatus] = None,
    ) -> List[Ticket]:
        q = db.query(Ticket)
        if team:
            q = q.filter(Ticket.owner_team == team)
        if status:
            q = q.filter(Ticket.status == status)
        return q.order_by(Ticket.created_at.desc()).all()

    def add_history(self, db: Session, **kwargs) -> TicketHistory:
        entry = TicketHistory(**kwargs)
        db.add(entry)
        return entry


ticket_crud = CRUDTicket(Ticket)
