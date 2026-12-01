import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base
from app.models.user import ProductType


class Priority(str, enum.Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
    critical = "Critical"


class Sentiment(str, enum.Enum):
    calm = "Calm"
    frustrated = "Frustrated"
    angry = "Angry"
    neutral = "Neutral"


class TicketStatus(str, enum.Enum):
    new = "New"
    under_review = "Under Review"
    reassigned = "Reassigned"
    resolved = "Resolved"
    pending_closure_approval = "Pending Closure Approval"
    closed = "Closed"
    returned_to_team = "Returned to Team"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_number = Column(String(20), unique=True, nullable=False, index=True)

    # Captured at intake (input mode)
    customer_name = Column(String(120), nullable=False)
    contact_details = Column(String(255), nullable=False)
    product_type = Column(Enum(ProductType, name="product_type_enum", values_callable=lambda e: [m.value for m in e]), nullable=False)
    issue_description = Column(Text, nullable=False)
    sentiment = Column(Enum(Sentiment, name="sentiment_enum", values_callable=lambda e: [m.value for m in e]), nullable=False, default=Sentiment.neutral)
    requested_outcome = Column(Text, nullable=False)

    # System-assigned
    priority = Column(Enum(Priority, name="priority_enum", values_callable=lambda e: [m.value for m in e]), nullable=False, default=Priority.medium)
    sla_due_at = Column(DateTime, nullable=False)
    status = Column(Enum(TicketStatus, name="ticket_status_enum", values_callable=lambda e: [m.value for m in e]), nullable=False, default=TicketStatus.new)

    owner_team = Column(Enum(ProductType, name="product_type_enum", values_callable=lambda e: [m.value for m in e]), nullable=False)
    owner_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    resolution_notes = Column(Text, nullable=True)
    manager_feedback = Column(Text, nullable=True)

    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    history = relationship(
        "TicketHistory", back_populates="ticket", order_by="TicketHistory.created_at",
        cascade="all, delete-orphan",
    )


class TicketHistory(Base):
    """Append-only audit trail — one row per workflow transition (routed,
    reassigned, closure_requested, closure_approved, closure_rejected)."""
    __tablename__ = "ticket_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=False)
    action = Column(String(60), nullable=False)
    from_team = Column(Enum(ProductType, name="product_type_enum", values_callable=lambda e: [m.value for m in e]), nullable=True)
    to_team = Column(Enum(ProductType, name="product_type_enum", values_callable=lambda e: [m.value for m in e]), nullable=True)
    actor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship("Ticket", back_populates="history")
