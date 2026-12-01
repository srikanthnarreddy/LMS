from typing import Optional

from pydantic import BaseModel

from app.models.user import ProductType, Role


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenPayload(BaseModel):
    sub: str  # user id
    role: Role
    team: Optional[ProductType] = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    full_name: str
    role: Role
    team: Optional[ProductType] = None
