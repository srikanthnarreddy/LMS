from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TeamBase(BaseModel):
    team_name: str = Field(min_length=1, max_length=100)

    @field_validator("team_name")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("team_name cannot be blank")
        return v


class TeamCreate(TeamBase):
    pass


class TeamUpdate(TeamBase):
    pass


class TeamOut(TeamBase):
    model_config = ConfigDict(from_attributes=True)

    team_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
