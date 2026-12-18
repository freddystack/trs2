from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from base_pagination_response import BasePaginationResponse
from base_respose import BaseResponse
from db_context import SessionLocal
from handlers.trip_files_handler import create_trip_file, create_trip_files, list_file_trips
from handlers.trip_handler import create_trip, get_trip, list_trips, update_trip
from schemas.trip_files_schema import CreateTripFile, ResponseTripFile
from schemas.trip_schema import TripCreate, TripResponse, TripUpdate

router = APIRouter(prefix="/trip-files", tags=["trip-files"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=BaseResponse[int])
def create(payload: CreateTripFile, db: Session = Depends(get_db)):
    return create_trip_file(db, payload)

@router.post("/create-multiple", response_model=BaseResponse[bool])
def create_multiple(payload: list[CreateTripFile], db: Session = Depends(get_db)):
    return create_trip_files(db, payload)


@router.get("", response_model=BaseResponse[BasePaginationResponse[ResponseTripFile]])
def list_all(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=100),
    trip_id: int = Query(..., ge=1),
    paginate: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    skip = (page - 1) * limit
    return list_file_trips(db, skip, limit, trip_id=trip_id, paginate=paginate)

# @router.get("/{trip_id}", response_model=BaseResponse[TripResponse])
# def get_one(trip_id: int, db: Session = Depends(get_db)):
#     return get_trip(db, trip_id)


# @router.patch("/{trip_id}", response_model=BaseResponse[bool])
# def update(trip_id: int, payload: TripUpdate, db: Session = Depends(get_db)):
#     return update_trip(db, trip_id, payload)


# @router.delete("/{trip_id}", response_model=BaseResponse[bool])
# def delete(trip_id: int, db: Session = Depends(get_db)):
#     return delete_trip(db, trip_id)
