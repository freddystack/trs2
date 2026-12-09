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