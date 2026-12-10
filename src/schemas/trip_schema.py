from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TripCreate(BaseModel):
    country: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=150)
    country: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=150)
    latitude: str = Field(min_length=1, max_length=150)
    longitude: str = Field(min_length=1, max_length=150)
    arrival_date: str = Field(min_length=1, max_length=150)
    departure_date: str = Field(default="", max_length=150)
    shared_real_time_location: bool = Field(default=False)
    account_id: int = Field(default=0, ge=0)
    hidden: bool = Field(default=False)
    transport_type: str = Field(min_length=1, max_length=50)




class TripUpdate(TripCreate):
    id: int = Field(default=0, ge=0)


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    country: str
    city: str
    address: str
    latitude: str
    longitude: str
    arrival_date: str
    departure_date: str
    shared_real_time_location: bool
    account_id: int