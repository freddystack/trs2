from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from base_respose import BaseResponse
from enums.global_enums import States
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
        avatar_image=payload.avatar_image,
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


def list_accounts(db: Session, skip: int, limit: int, include_deleted: bool) -> list[dict]:
    query = db.query(Account)
    if not include_deleted:
        query = query.filter(or_(Account.deleted_at == "", Account.deleted_at.is_(None)))

    accounts = query.offset(skip).limit(limit).all()
    return [_serialize_account(account) for account in accounts]


def get_account(db: Session, account_id: int) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return _serialize_account(account)


def update_account(db: Session, account_id: int, payload: AccountUpdate) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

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
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="user_name, email or mobile already exists",
        )

    return _serialize_account(account)


def delete_account(db: Session, account_id: int) -> dict:
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

    if account.deleted_at:
        return _serialize_account(account)

    account.deleted_at = _now_iso()
    account.updated_at = account.deleted_at
    account.state = States.INACTIVE
    db.commit()
    db.refresh(account)
    return _serialize_account(account)
