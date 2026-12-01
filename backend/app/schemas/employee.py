from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

MOBILE_MAX = 999_999_999_999_999


class EmployeeBase(BaseModel):
    team_id: Optional[int] = Field(default=None, ge=0)
    emp_name: str = Field(min_length=1, max_length=120)
    emp_role: Optional[int] = Field(default=None, ge=0)
    emp_doj: date
    mobile_no: int = Field(gt=0, le=MOBILE_MAX)
    emp_manager: Optional[int] = Field(default=None, gt=0)
    emp_relieving: Optional[int] = Field(default=None, ge=0)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""
    team_id: Optional[int] = Field(default=None, ge=0)
    emp_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    emp_role: Optional[int] = Field(default=None, ge=0)
    emp_doj: Optional[date] = None
    mobile_no: Optional[int] = Field(default=None, gt=0, le=MOBILE_MAX)
    emp_manager: Optional[int] = Field(default=None, gt=0)
    emp_relieving: Optional[int] = Field(default=None, ge=0)


class EmployeeOut(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)

    emp_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
