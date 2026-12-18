from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from base_pagination_response import BasePaginationResponse
from base_respose import BaseResponse
from enums.global_enums import States
from helpers.base64Helper import base_64_helper, convert_base64_to_file
from models.account import Account
from schemas.account_schema import AccountCreate, AccountUpdate, StateSchema


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _database_state(state: StateSchema) -> States:
    return States(state.value)


def _serialize_account(account: Account) -> dict:
    return {
        "id": account.id,
        "user_name": account.user_name,
        "full_name": account.full_name,
        "country": account.country,
        "city": account.city,
        "email": account.email,
        "mobile": account.mobile,
        "email_verified": account.email_verified,
        "avatar_image": account.avatar_image,
        "created_at": account.created_at,
        "updated_at": account.updated_at,
        "deleted_at": account.deleted_at,
        "state": account.state.value,
    }


def create_account(db: Session, payload: AccountCreate) -> BaseResponse[bool]:
    
    if payload.avatar_image is not None:
        avatar_url = convert_base64_to_file(payload.avatar_image)
        
        
    now = _now_iso()
    account = Account(
        user_name=payload.user_name,
        full_name=payload.full_name,
        country=payload.country,
        city=payload.city,
        email=payload.email,
        mobile=payload.mobile,
        email_verified=False,
        password=payload.password,
        avatar_image=avatar_url if payload.avatar_image is not None else "",
        created_at=now,
        updated_at=now,
        deleted_at="",
        state=States.ACTIVE,
    )

    db.add(account)
    try:
        db.commit()
        db.refresh(account)
    except IntegrityError as e:
        print(f"IntegrityError: {e.orig}")
        db.rollback()
        return BaseResponse(success=False, data=False, message="user_name, email or mobile already exists", status=status.HTTP_409_CONFLICT)
        

    return BaseResponse(success=True, data=True, message="Account created successfully", status=status.HTTP_201_CREATED)


def list_accounts(db: Session, skip: int, limit: int, include_deleted: bool) -> BaseResponse[BasePaginationResponse[dict]]:
    query = db.query(Account)
    if not include_deleted:
        query = query.filter(or_(Account.deleted_at == "", Account.deleted_at.is_(None)))

    total_items = query.with_entities(func.count()).scalar() or 0
    accounts = query.offset(skip).limit(limit).all()
    results = [_serialize_account(account) for account in accounts]
    total_pages = (total_items + limit - 1) // limit if total_items else 0
    current_page = (skip // limit) + 1

    pagination = BasePaginationResponse[dict](
        current_page=current_page,
        total_pages=total_pages,
        page_size=limit,
        total_items=total_items,
        results=results,
    )

    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Accounts retrieved successfully",
        success=True,
        data=pagination,
    )


def get_account(db: Session, account_id: int) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        return BaseResponse(
            status=status.HTTP_404_NOT_FOUND,
            message="Account not found",
            success=False,
            data=None,
        )
    return BaseResponse(
        status=status.HTTP_200_OK,
        message="Account retrieved successfully",
        success=True,
        data=_serialize_account(account),
    )


def update_account(db: Session, account_id: int, payload: AccountUpdate) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        return BaseResponse(
            status=status.HTTP_404_NOT_FOUND,
            message="Account not found",
            success=False,
            data=False,
        )

    changes = payload.model_dump(exclude_unset=True)
    if "state" in changes:
        changes["state"] = _database_state(changes["state"])

    for field, value in changes.items():
        setattr(account, field, value)

    account.updated_at = _now_iso()

    try:
        db.commit()
        db.refresh(account)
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
        message="Account updated successfully",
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