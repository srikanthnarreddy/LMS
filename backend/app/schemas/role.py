from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RoleBase(BaseModel):
    role_name: str = Field(min_length=1, max_length=100)

    @field_validator("role_name")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("role_name cannot be blank")
        return v


class RoleCreate(RoleBase):
    pass


class RoleUpdate(RoleBase):
    pass


class RoleOut(RoleBase):
    model_config = ConfigDict(from_attributes=True)

    role_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
