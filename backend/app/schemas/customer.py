from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CustomerBase(BaseModel):
    cust_name: str = Field(min_length=1, max_length=120)
    mobile_no: int = Field(gt=0, le=999_999_999_999_999)
    cust_profession: Optional[str] = Field(default=None, max_length=50)
    cust_salary_range: Optional[int] = Field(default=None, ge=0)


class CustomerCreate(CustomerBase):
    cust_created_date: Optional[date] = None  # defaults to today


class CustomerUpdate(BaseModel):
    """Partial update: only the fields sent are changed."""
    cust_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    mobile_no: Optional[int] = Field(default=None, gt=0, le=999_999_999_999_999)
    cust_profession: Optional[str] = Field(default=None, max_length=50)
    cust_salary_range: Optional[int] = Field(default=None, ge=0)
    cust_created_date: Optional[date] = None


class CustomerOut(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    cust_id: int
    cust_created_date: date
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_validator("cust_profession", mode="before")
    @classmethod
    def _strip_char_padding(cls, v):
        # Postgres CHAR(n) pads stored values with trailing spaces.
        return v.rstrip() if isinstance(v, str) else v
