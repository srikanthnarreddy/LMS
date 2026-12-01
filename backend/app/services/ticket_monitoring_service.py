from sqlalchemy.orm import Session

from app.core.exceptions import AppError, NotFoundError
from app.crud.ticket_monitoring import ticket_monitoring_crud
from app.models.customer import Customer
from app.models.employee import Employee
from app.models.role import RoleRecord
from app.models.team import Team
from app.models.ticket_monitoring import TicketMonitoring
from app.schemas.ticket_monitoring import TicketMonitoringCreate, TicketMonitoringUpdate
from app.services.common import ensure_references_exist

# field on ticket_monitoring -> (model it refers to, label used in error messages)
_REFERENCES = {
    "customer_id": (Customer, "Customer"),
    "role_id": (RoleRecord, "Role"),
    "team_id": (Team, "Team"),
    "handler_id": (Employee, "Handler (employee)"),
}


def get_entry(db: Session, tm_id: int) -> TicketMonitoring:
    entry = ticket_monitoring_crud.get(db, tm_id)
    if not entry:
        raise NotFoundError("Ticket monitoring entry not found.")
    return entry


def create_entry(db: Session, payload: TicketMonitoringCreate) -> TicketMonitoring:
    data = payload.model_dump(exclude_none=True)
    ensure_references_exist(db, data, _REFERENCES)
    return ticket_monitoring_crud.create(db, data)


def update_entry(db: Session, tm_id: int, payload: TicketMonitoringUpdate) -> TicketMonitoring:
    entry = get_entry(db, tm_id)
    data = payload.model_dump(exclude_unset=True)
    for required in ("case_id", "status", "date"):
        if required in data and data[required] is None:
            raise AppError(f"{required} cannot be cleared.")
    ensure_references_exist(db, data, _REFERENCES)
    return ticket_monitoring_crud.update(db, entry, data)


def delete_entry(db: Session, tm_id: int) -> None:
    ticket_monitoring_crud.remove(db, get_entry(db, tm_id))
