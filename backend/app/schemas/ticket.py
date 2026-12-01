import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.ticket import Priority, Sentiment, TicketStatus
from app.models.user import ProductType


# ---- Intake (input mode) ---------------------------------------------
class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=120)
    contact_details: str = Field(min_length=1, max_length=255)
    product_type: ProductType
    issue_description: str = Field(min_length=1)
    sentiment: Sentiment = Sentiment.neutral
    requested_outcome: str = Field(min_length=1)


# ---- History / audit trail ---------------------------------------------
class TicketHistoryOut(BaseModel):
    action: str
    from_team: Optional[ProductType] = None
    to_team: Optional[ProductType] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- View mode: detail -------------------------------------------------
class TicketOut(BaseModel):
    id: uuid.UUID
    ticket_number: str
    customer_name: str
    contact_details: str
    product_type: ProductType
    issue_description: str
    sentiment: Sentiment
    requested_outcome: str
    priority: Priority
    sla_due_at: datetime
    status: TicketStatus
    owner_team: ProductType
    resolution_notes: Optional[str] = None
    manager_feedback: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None
    history: List[TicketHistoryOut] = []

    class Config:
        from_attributes = True


# ---- View mode: list (lighter shape for the ledger table) -------------
class TicketListOut(BaseModel):
    id: uuid.UUID
    ticket_number: str
    customer_name: str
    product_type: ProductType
    priority: Priority
    status: TicketStatus
    owner_team: ProductType
    sla_due_at: datetime

    class Config:
        from_attributes = True


# ---- Workflow actions ----------------------------------------------------
class ReassignRequest(BaseModel):
    to_team: ProductType
    reason: str = Field(min_length=1)


class ResolveRequest(BaseModel):
    resolution_notes: str = Field(min_length=1)


class ClosureDecisionRequest(BaseModel):
    approve: bool
    feedback: Optional[str] = None  # required when approve=False
