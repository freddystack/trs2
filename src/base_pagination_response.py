from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import status


class BasePaginationResponse[T](BaseModel):
    current_page: int = Field(..., description="Current page number")
    total_pages: int = Field(..., description="Total number of pages")
    page_size: int = Field(..., description="Number of items per page")
    total_items: int = Field(..., description="Total number of items")
    results: List[T] = Field(..., description="Response data")