from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.crud.ticket_monitoring import ticket_monitoring_crud
from app.models.user import User
from app.schemas import ticket_monitoring as schemas
from app.services import ticket_monitoring_service as service

router = APIRouter(prefix="/ticket-monitoring", tags=["ticket monitoring"])


@router.post("", response_model=schemas.TicketMonitoringOut, status_code=201)
def create_entry(
    payload: schemas.TicketMonitoringCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return service.create_entry(db, payload)


@router.get("", response_model=List[schemas.TicketMonitoringOut])
def list_entries(
    case_id: Optional[str] = None,
    customer_id: Optional[int] = None,
    team_id: Optional[int] = None,
    handler_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return ticket_monitoring_crud.get_multi(
        db, case_id=case_id, customer_id=customer_id, team_id=team_id,
        handler_id=handler_id, status=status, skip=skip, limit=limit,
    )


@router.get("/{tm_id}", response_model=schemas.TicketMonitoringOut)
def get_entry(tm_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return service.get_entry(db, tm_id)


@router.patch("/{tm_id}", response_model=schemas.TicketMonitoringOut)
def update_entry(
    tm_id: int,
    payload: schemas.TicketMonitoringUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return service.update_entry(db, tm_id, payload)


@router.delete("/{tm_id}", status_code=204)
def delete_entry(tm_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    service.delete_entry(db, tm_id)
    return Response(status_code=204)
