

import datetime
import logging
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from base_pagination_response import BasePaginationResponse
from base_respose import BaseResponse
from helpers.base64Helper import convert_base64_to_file
from models.trip_files import TripFile
from schemas.trip_files_schema import CreateTripFile
from fastapi import HTTPException, status
from sqlalchemy import func, or_

from services.firebase_storage_service import upload_media

logger = logging.getLogger(__name__)


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def _serialize_file_trip(trip: TripFile) -> dict:
    return {
        "id": trip.id,
        "file_path": trip.file_path,
        "type": trip.type,
        "description": trip.description,
        "created_at": trip.created_at,
        "updated_at": trip.updated_at,
    }           
      
def create_trip_file(db: Session, payload: CreateTripFile) -> BaseResponse[int]:
    now = _now_iso()
    
    url = None
    if payload.file is not None:
        base_64_result = convert_base64_to_file(payload.file)
        url = upload_media(base_64_result, payload.file.file_name, payload.file.content_type, "trip_files")
        
    
  
    trip = TripFile(
        file_path=url,
        type=payload.type,
        description=payload.description,
        trip_id=payload.trip_id,
        created_at=now,
        updated_at=now,
        deleted_at=None,
    )

    db.add(trip)
    try:
        db.commit()
        db.refresh(trip)
        trip_id = trip.id
    except IntegrityError as e:
        db.rollback()
        logger.error(
            "Trip file integrity error (sqlstate=%s, constraint=%s)",
            getattr(e.orig, "sqlstate", None),
            getattr(getattr(e.orig, "diag", None), "constraint_name", None),
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear el archivo por un conflicto de integridad.",
        ) from e
        

    return BaseResponse(success=True, data=trip_id, message="Trip file created successfully", status=status.HTTP_201_CREATED)

def create_trip_files(db: Session, payload: list[CreateTripFile]) -> BaseResponse[bool]:
    now = _now_iso()
    trips: list[TripFile] = []

    for file_payload in payload:
        
        url = None
        if file_payload.file is not None:
            base_64_result = convert_base64_to_file(file_payload.file)
            url = upload_media(base_64_result, file_payload.file.file_name, file_payload.file.content_type, "trip_files")
        
        
        trip = TripFile(
            file_path=url,
            type=file_payload.type,
            description=file_payload.description,
            trip_id=file_payload.trip_id,
            created_at=now,
            updated_at=now,
            deleted_at=None,
        )
        db.add(trip)
        trips.append(trip)

    try:
        db.commit()
        for trip in trips:
            db.refresh(trip)
    except IntegrityError as e:
        db.rollback()
        logger.error(
            "Trip files integrity error (sqlstate=%s, constraint=%s)",
            getattr(e.orig, "sqlstate", None),
            getattr(getattr(e.orig, "diag", None), "constraint_name", None),
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudieron crear los archivos por un conflicto de integridad.",
        ) from e

    return BaseResponse(
        success=True,
        data=True,
        message="Trip files created successfully",
        status=status.HTTP_201_CREATED,
    )
    
def list_file_trips(db: Session, skip: int, limit: int, trip_id: int, paginate: bool) -> BaseResponse[BasePaginationResponse[dict]]:
    query = db.query(TripFile).filter(TripFile.trip_id == trip_id)

    total_items = query.with_entities(func.count()).scalar() or 0

    if paginate:
        trip_files = query.offset(skip).limit(limit).all()
        total_pages = (total_items + limit - 1) // limit if total_items else 0
        current_page = (skip // limit) + 1
        page_size = limit
    else:
        trip_files = query.all()
        total_pages = 1 if total_items else 0
        current_page = 1
        page_size = total_items

    results = [_serialize_file_trip(trip_file) for trip_file in trip_files]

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