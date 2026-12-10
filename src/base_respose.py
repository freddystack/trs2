from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import status


class BaseResponse[T](BaseModel):
    status: int = Field(..., description="HTTP status code")
    message: str = Field(..., description="Response message")
    success: bool = Field(..., description="Indicates if the request was successful")
    data: T = Field(..., description="Response data")
    errors: Optional[List[str]] = Field(default=None, description="Error details if any")