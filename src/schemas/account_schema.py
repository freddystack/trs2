from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class StateSchema(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    BLOCKED = "blocked"


class AccountBase(BaseModel):
    user_name: str = Field(min_length=1, max_length=150)
    full_name: str = Field(min_length=1, max_length=150)
    country: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=1, max_length=150)
    mobile: str = Field(min_length=1, max_length=150)
    email_verified: bool = False
    avatar_image: str = Field(default="", max_length=150)
    state: StateSchema = StateSchema.ACTIVE


class AccountCreate(AccountBase):
    password: str = Field(min_length=1, max_length=150)


class AccountUpdate(BaseModel):
    user_name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    country: Optional[str] = Field(default=None, min_length=1, max_length=150)
    city: Optional[str] = Field(default=None, min_length=1, max_length=150)
    email: Optional[str] = Field(default=None, min_length=1, max_length=150)
    mobile: Optional[str] = Field(default=None, min_length=1, max_length=150)
    email_verified: Optional[bool] = None
    password: Optional[str] = Field(default=None, min_length=1, max_length=150)
    avatar_image: Optional[str] = Field(default=None, max_length=150)
    state: Optional[StateSchema] = None


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_name: str
    full_name: str
    country: str
    city: str
    email: str
    mobile: str
    email_verified: bool
    avatar_image: str
    created_at: str
    updated_at: str
    deleted_at: str
    state: StateSchema
