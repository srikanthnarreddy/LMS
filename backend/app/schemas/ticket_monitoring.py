# `datetime as dt` because one field is literally named `date`; annotating it as
# `date: date` would shadow the type inside the class body.
import datetime as dt
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

MOBILE_PATTERN = r"^\+?[0-9][0-9 -]{6,18}[0-9]$"


def _strip_required(v: str, field: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError(f"{field} cannot be blank")
    return v


class TicketMonitoringCreate(BaseModel):
    case_id: str = Field(min_length=1, max_length=50)
    customer_id: Optional[int] = Field(default=None, gt=0)
    role_id: Optional[int] = Field(default=None, gt=0)
    cust_mobile_no: Optional[str] = Field(default=None, max_length=20, pattern=MOBILE_PATTERN)
    team_id: Optional[int] = Field(default=None, gt=0)
    status: str = Field(min_length=1, max_length=100)
    handler_id: Optional[int] = Field(default=None, gt=0)
    comments: Optional[str] = Field(default=None, max_length=500)
    date: Optional[dt.date] = None  # defaults to today

    @field_validator("case_id", "status")
    @classmethod
    def _not_blank(cls, v: str, info) -> str:
        return _strip_required(v, info.field_name)


class TicketMonitoringUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""
    case_id: Optional[str] = Field(default=None, min_length=1, max_length=50)
    customer_id: Optional[int] = Field(default=None, gt=0)
    role_id: Optional[int] = Field(default=None, gt=0)
    cust_mobile_no: Optional[str] = Field(default=None, max_length=20, pattern=MOBILE_PATTERN)
    team_id: Optional[int] = Field(default=None, gt=0)
    status: Optional[str] = Field(default=None, min_length=1, max_length=100)
    handler_id: Optional[int] = Field(default=None, gt=0)
    comments: Optional[str] = Field(default=None, max_length=500)
    date: Optional[dt.date] = None

    @field_validator("case_id", "status")
    @classmethod
    def _not_blank(cls, v: Optional[str], info) -> Optional[str]:
        return None if v is None else _strip_required(v, info.field_name)


class TicketMonitoringOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tm_id: int
    case_id: str
    customer_id: Optional[int] = None
    role_id: Optional[int] = None
    cust_mobile_no: Optional[str] = None
    team_id: Optional[int] = None
    status: str
    handler_id: Optional[int] = None
    comments: Optional[str] = None
    date: dt.date
    created_at: Optional[dt.datetime] = None
    updated_at: Optional[dt.datetime] = None
