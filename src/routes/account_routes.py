from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from base_pagination_response import BasePaginationResponse
from base_respose import BaseResponse
from db_context import SessionLocal
from handlers.account_handler import (
    create_account,
    delete_account,
    get_account,
    list_accounts,
    update_account,
)
from schemas.account_schema import AccountCreate, AccountResponse, AccountUpdate

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=BaseResponse[bool])
def create(payload: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, payload)


@router.get("", response_model=BaseResponse[BasePaginationResponse[AccountResponse]])
def list_all(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=100),
    include_deleted: bool = False,
    db: Session = Depends(get_db),
):
    skip = (page - 1) * limit
    return list_accounts(db, skip, limit, include_deleted)


@router.get("/{account_id}", response_model=BaseResponse[AccountResponse])
def get_one(account_id: int, db: Session = Depends(get_db)):
    return get_account(db, account_id)


@router.patch("/{account_id}", response_model=BaseResponse[bool])
def update(account_id: int, payload: AccountUpdate, db: Session = Depends(get_db)):
    return update_account(db, account_id, payload)


@router.delete("/{account_id}", response_model=BaseResponse[bool])
def delete(account_id: int, db: Session = Depends(get_db)):
    return delete_account(db, account_id)
