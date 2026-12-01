import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, require_role
from app.core.exceptions import NotFoundError
from app.crud.ticket import ticket_crud
from app.models.ticket import TicketStatus
from app.models.user import User, ProductType, Role
from app.schemas import ticket as schemas
from app.services import ticket_service

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=schemas.TicketOut, status_code=201)
def create_ticket(
    payload: schemas.TicketCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(Role.executive, Role.manager)),
):
    return ticket_service.create_ticket(db, payload, actor)


@router.get("", response_model=List[schemas.TicketListOut])
def list_tickets(
    team: Optional[ProductType] = None,
    status: Optional[TicketStatus] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    # Team members are scoped to their own team regardless of the query param.
    effective_team = actor.team if actor.role == Role.team_member else team
    return ticket_crud.list_filtered(db, team=effective_team, status=status)


@router.get("/{ticket_id}", response_model=schemas.TicketOut)
def get_ticket(
    ticket_id: uuid.UUID,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    ticket = ticket_crud.get(db, ticket_id)
    if not ticket:
        raise NotFoundError("Ticket not found.")
    return ticket


@router.patch("/{ticket_id}/reassign", response_model=schemas.TicketOut)
def reassign_ticket(
    ticket_id: uuid.UUID,
    payload: schemas.ReassignRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(Role.team_member)),
):
    return ticket_service.reassign_ticket(db, ticket_id, payload, actor)


@router.patch("/{ticket_id}/resolve", response_model=schemas.TicketOut)
def resolve_ticket(
    ticket_id: uuid.UUID,
    payload: schemas.ResolveRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(Role.team_member)),
):
    return ticket_service.resolve_ticket(db, ticket_id, payload, actor)


@router.patch("/{ticket_id}/closure-decision", response_model=schemas.TicketOut)
def closure_decision(
    ticket_id: uuid.UUID,
    payload: schemas.ClosureDecisionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(Role.manager)),
):
    return ticket_service.decide_closure(db, ticket_id, payload, actor)
