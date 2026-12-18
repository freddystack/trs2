from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from base_pagination_response import BasePaginationResponse
from base_respose import BaseResponse
from enums.global_enums import States, TransportTypes
from helpers.base64Helper import convert_base64_to_file
from models.account import Account
from models.trips import Trip
from schemas.account_schema import AccountCreate, AccountUpdate, StateSchema
from schemas.trip_schema import TripCreate, TripUpdate
from services.firebase_storage_service import upload_media


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _database_state(state: StateSchema) -> States:
    return States(state.value)


def _serialize_trip(trip: Trip) -> dict:
    return {
        "id": trip.id,
        "country": trip.country,
        "city": trip.city,
        "address": trip.address,
        "latitude": trip.latitude,
        "longitude": trip.longitude,
        "arrival_date": trip.arrival_date,
        "departure_date": trip.departure_date,
        "transport_type": trip.transport_type.value,
        "shared_real_time_location": trip.shared_real_time_location,
        "hidden": trip.hidden,
        "account_id": trip.account_id,
        "description": trip.description,
    }




def _database_transport_type(transport_type: str) -> TransportTypes:
    return TransportTypes(transport_type)

def create_trip(db: Session, payload: TripCreate) -> BaseResponse[bool]:
    now = _now_iso()
    trip = Trip(
        country=payload.country,
        city=payload.city,
        address=payload.address,
        latitude=payload.latitude,
        longitude=payload.longitude,
        arrival_date=payload.arrival_date,
        departure_date=payload.departure_date,
        shared_real_time_location=payload.shared_real_time_location,
        hidden=payload.hidden,
        transport_type=_database_transport_type(payload.transport_type),
        account_id=payload.account_id,
        description=payload.description,
    )

    db.add(trip)
    try:
        db.commit()
        db.refresh(trip)
        trip_id = trip.id
    except IntegrityError as e:
        print(f"IntegrityError: {e.orig}")
        db.rollback()
        return BaseResponse(success=False, data=None, message="user_name, email or mobile already exists", status=status.HTTP_409_CONFLICT)
        

    return BaseResponse(success=True, data=trip_id, message="Trip created successfully", status=status.HTTP_201_CREATED)

def list_trips(db: Session, skip: int, limit: int, account_id: int, paginate: bool) -> BaseResponse[BasePaginationResponse[dict]]:
    query = db.query(Trip).filter(Trip.account_id == account_id)

    total_items = query.with_entities(func.count()).scalar() or 0

    if paginate:
        trips = query.offset(skip).limit(limit).all()
        total_pages = (total_items + limit - 1) // limit if total_items else 0
        current_page = (skip // limit) + 1
        page_size = limit
    else:
        trips = query.all()
        total_pages = 1 if total_items else 0
        current_page = 1
        page_size = total_items

    results = [_serialize_trip(trip) for trip in trips]

    pagination = BasePaginationResponse[dict](
        current_page=current_page,
        total_pages=total_pages,
        page_size=page_size,
        total_items=total_items,
        results=results,
    )

    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Trips retrieved successfully",
        success=True,
        data=pagination,
    )


def get_trip(db: Session, trip_id: int) -> dict:
    trip = db.get(Trip, trip_id)
    if trip is None:
        return BaseResponse(
            status=status.HTTP_404_NOT_FOUND,
            message="Trip not found",
            success=False,
            data=None,
        )
    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Trip retrieved successfully",
        success=True,
        data=_serialize_trip(trip),
    )


def update_trip(db: Session, trip_id: int, payload: TripUpdate) -> dict:
    trip = db.get(Trip, trip_id)
    if trip is None:
        return BaseResponse(
            status=status.HTTP_404_NOT_FOUND,
            message="Trip not found",
            success=False,
            data=False,
        )
        
        

    changes = payload.model_dump(exclude_unset=True)
    if "state" in changes:
        changes["state"] = _database_state(changes["state"])

    for field, value in changes.items():
        setattr(trip, field, value)

    trip.updated_at = _now_iso()

    try:
        db.commit()
        db.refresh(trip)
    except IntegrityError:
        db.rollback()
        return BaseResponse(
            status=status.HTTP_409_CONFLICT,
            message="user_name, email or mobile already exists",
            success=False,
            data=False,
        )

    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Trip updated successfully",
        success=True,
        data=True,
    )


def delete_account(db: Session, account_id: int) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        return BaseResponse(
            status=status.HTTP_404_NOT_FOUND,
            message="Account not found",
            success=False,
            data=False,
        )

    if account.deleted_at:
        return BaseResponse(
            status=status.HTTP_200_OK,
            message="Account already deleted",
            success=True,
            data=True,
        )

    account.deleted_at = _now_iso()
    account.updated_at = account.deleted_at
    account.state = States.INACTIVE
    db.commit()
    db.refresh(account)
    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Account deleted successfully",
        success=True,
        data=True,
    )