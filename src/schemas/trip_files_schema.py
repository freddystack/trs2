from pydantic import BaseModel
from enums.global_enums import FileTypes
from helpers.base64Helper import base_64_helper


class CreateTripFile(BaseModel):
    file: base_64_helper | None = None
    type: FileTypes
    description: str | None = None
    trip_id: int
    
    
class ResponseTripFile(BaseModel):
    id: int
    type: FileTypes
    description: str | None = None
    file_path: str | None = None
    created_at: str
    updated_at: str