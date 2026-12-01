import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, String, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID

from app.db.base_class import Base


class ProductType(str, enum.Enum):
    cards = "Cards"
    loan = "Loan"
    insurance = "Insurance"
    real_estate = "Real Estate"


class Role(str, enum.Enum):
    executive = "Executive"
    team_member = "Team Member"
    manager = "Manager"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(80), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(Role, name="role_enum", values_callable=lambda e: [m.value for m in e]), nullable=False, default=Role.executive)
    team = Column(Enum(ProductType, name="product_type_enum", values_callable=lambda e: [m.value for m in e]), nullable=True)  # null for exec/manager
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
