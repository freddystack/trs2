from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.trips import Trip
    from models.followers import Follower
    from models.followings import Following
    from models.comments import Comment
    from models.user_commet_interaction import UserCommentInteraction
    from models.user_trip_file_interaction import UserTripFileInteraction
    from models.user_trips_interaction import UserTripInteraction

from sqlalchemy import String, Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from enums.global_enums import States


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_name: Mapped[str] = mapped_column(String(150), unique=True)
    full_name: Mapped[str] = mapped_column(String(150))
    country: Mapped[str] = mapped_column(String(150))
    city: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    mobile: Mapped[str] = mapped_column(String(150), unique=True)
    email_verified: Mapped[bool] = mapped_column(default=False)
    password: Mapped[str] = mapped_column(String(150))
    avatar_image: Mapped[str] = mapped_column(String(150))
    created_at: Mapped[str] = mapped_column(String(150))
    updated_at: Mapped[str] = mapped_column(String(150))
    deleted_at: Mapped[str] = mapped_column(String(150))
    state: Mapped[States] = mapped_column(
        SQLAlchemyEnum(States, name="accounts_state"),
        default=States.ACTIVE,
        nullable=False
    )

    #? relationships
    trips: Mapped[list["Trip"]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan")
    followers: Mapped[list["Follower"]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan")
    followings: Mapped[list["Following"]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan")
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="by_account",
        cascade="all, delete-orphan")
    user_comment_interactions: Mapped[list["UserCommentInteraction"]] = relationship(
        back_populates="by_account",
        cascade="all, delete-orphan")
    user_trips_interactions: Mapped[list["UserTripInteraction"]] = relationship(
        back_populates="by_account",
        cascade="all, delete-orphan")
    user_trips_file_interactions: Mapped[list["UserTripFileInteraction"]] = relationship(
        back_populates="by_account",
        cascade="all, delete-orphan")