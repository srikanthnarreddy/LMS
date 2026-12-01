import uuid
from typing import Optional

from pydantic import BaseModel

from app.models.user import ProductType, Role


class UserOut(BaseModel):
    id: uuid.UUID
    username: str
    full_name: str
    role: Role
    team: Optional[ProductType] = None
    is_active: bool

    class Config:
        from_attributes = True
