
from typing import Literal

from pydantic import BaseModel, ConfigDict


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int


class UserResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    full_name: str

    email: str

    role: Literal["admin", "user"]

    is_active: bool
