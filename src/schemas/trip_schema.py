from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from helpers.base64Helper import base_64_helper
from models.trip_files import TripFile

class TransportTypeSchema(str, Enum):
    PLANE = "plane"
    TRAIN = "train"
    BUS = "bus"
    CAR = "car"
    SHIP = "ship"
    BIKE = "bike"
    TAXI = "taxi"
    WALK = "walk"
    RUN = "run"
    UNASSIGNED = "unassigned"
    
class TripCreate(BaseModel):
    country: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=150)
    country: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=450)
    latitude: str = Field(min_length=1, max_length=150)
    longitude: str = Field(min_length=1, max_length=150)
    arrival_date: str = Field(min_length=1, max_length=150)
    departure_date: str = Field(default="", max_length=150)
    shared_real_time_location: bool = Field(default=False)
    account_id: int = Field(default=0, ge=0)
    hidden: bool = Field(default=False)
    transport_type: str = Field(min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, max_length=150)




class TripUpdate(BaseModel):
    description: Optional[str] = Field(default=None, max_length=150)
    
    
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
    hidden: bool
    transport_type: TransportTypeSchema
    description: Optional[str]