import uuid
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ConflictError, AuthorizationError
from app.crud.ticket import ticket_crud
from app.models.ticket import Ticket, TicketStatus, Priority, Sentiment
from app.models.user import User, ProductType, Role
from app.schemas.ticket import TicketCreate, ReassignRequest, ResolveRequest, ClosureDecisionRequest

SLA_HOURS = {Priority.critical: 4, Priority.high: 24, Priority.medium: 72, Priority.low: 120}

ACTIONABLE_STATUSES = {
    TicketStatus.new, TicketStatus.under_review,
    TicketStatus.reassigned, TicketStatus.returned_to_team,
}


def _assign_priority(sentiment: Sentiment) -> Priority:
    # Simple heuristic placeholder — replace with real triage rules.
    if sentiment == Sentiment.angry:
        return Priority.high
    if sentiment == Sentiment.frustrated:
        return Priority.medium
    return Priority.low


def _next_ticket_number(db: Session) -> str:
    return f"TCK-{ticket_crud.count(db) + 1:06d}"


def _get_or_404(db: Session, ticket_id: uuid.UUID) -> Ticket:
    ticket = ticket_crud.get(db, ticket_id)
    if not ticket:
        raise NotFoundError("Ticket not found.")
    return ticket


def create_ticket(db: Session, payload: TicketCreate, actor: User) -> Ticket:
    priority = _assign_priority(payload.sentiment)
    ticket = Ticket(
        id=uuid.uuid4(),
        ticket_number=_next_ticket_number(db),
        customer_name=payload.customer_name,
        contact_details=payload.contact_details,
        product_type=payload.product_type,
        issue_description=payload.issue_description,
        sentiment=payload.sentiment,
        requested_outcome=payload.requested_outcome,
        priority=priority,
        sla_due_at=datetime.utcnow() + timedelta(hours=SLA_HOURS[priority]),
        status=TicketStatus.new,
        owner_team=payload.product_type,
        created_by=actor.id,
    )
    db.add(ticket)
    db.flush()
    ticket_crud.add_history(
        db, ticket_id=ticket.id, action="routed", to_team=payload.product_type,
        actor_id=actor.id, notes="Ticket created and routed by product type.",
    )
    db.commit()
    db.refresh(ticket)
    return ticket


def _require_owner_team_member(ticket: Ticket, actor: User) -> None:
    if actor.role != Role.team_member or actor.team != ticket.owner_team:
        raise AuthorizationError("Only a member of the owning team can act on this case.")
    if ticket.status not in ACTIONABLE_STATUSES:
        raise ConflictError(f"Ticket is not actionable in status '{ticket.status.value}'.")


def reassign_ticket(db: Session, ticket_id: uuid.UUID, payload: ReassignRequest, actor: User) -> Ticket:
    ticket = _get_or_404(db, ticket_id)
    _require_owner_team_member(ticket, actor)
    from_team = ticket.owner_team
    ticket.owner_team = payload.to_team
    ticket.status = TicketStatus.reassigned
    ticket_crud.add_history(
        db, ticket_id=ticket.id, action="reassigned", from_team=from_team,
        to_team=payload.to_team, actor_id=actor.id, notes=payload.reason,
    )
    db.commit()
    db.refresh(ticket)
    return ticket


def resolve_ticket(db: Session, ticket_id: uuid.UUID, payload: ResolveRequest, actor: User) -> Ticket:
    ticket = _get_or_404(db, ticket_id)
    _require_owner_team_member(ticket, actor)
    ticket.status = TicketStatus.pending_closure_approval
    ticket.resolution_notes = payload.resolution_notes
    ticket_crud.add_history(
        db, ticket_id=ticket.id, action="closure_requested",
        actor_id=actor.id, notes=payload.resolution_notes,
    )
    db.commit()
    db.refresh(ticket)
    return ticket


def decide_closure(db: Session, ticket_id: uuid.UUID, payload: ClosureDecisionRequest, actor: User) -> Ticket:
    if actor.role != Role.manager:
        raise AuthorizationError("Only a manager can approve or reject case closure.")
    ticket = _get_or_404(db, ticket_id)
    if ticket.status != TicketStatus.pending_closure_approval:
        raise ConflictError("Ticket is not awaiting closure approval.")

    if payload.approve:
        ticket.status = TicketStatus.closed
        ticket.closed_at = datetime.utcnow()
        ticket_crud.add_history(db, ticket_id=ticket.id, action="closure_approved", actor_id=actor.id)
    else:
        if not payload.feedback:
            raise ConflictError("Feedback is required when rejecting closure.")
        ticket.status = TicketStatus.returned_to_team
        ticket.manager_feedback = payload.feedback
        ticket_crud.add_history(
            db, ticket_id=ticket.id, action="closure_rejected",
            actor_id=actor.id, notes=payload.feedback,
        )
    db.commit()
    db.refresh(ticket)
    return ticket
