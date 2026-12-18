from sqlalchemy import String, Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey

from enums.global_enums import TransportTypes


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    country: Mapped[str] = mapped_column(String(150))
    city: Mapped[str] = mapped_column(String(150))
    address: Mapped[str] = mapped_column(String(450))
    latitude: Mapped[str] = mapped_column(String(150))
    longitude: Mapped[str] = mapped_column(String(150))
    arrival_date: Mapped[str] = mapped_column(String(150))
    departure_date: Mapped[str] = mapped_column(String(150))
    transport_type: Mapped[TransportTypes] = mapped_column(
        SQLAlchemyEnum(TransportTypes, name="trips_transport_type"),
        default=TransportTypes.UNASSIGNED,
        nullable=False
    )
    shared_real_time_location: Mapped[bool] = mapped_column(default=False)
    hidden: Mapped[bool] = mapped_column(default=False)
    description: Mapped[str] = mapped_column(String(150), nullable=True)

    #? relationships
    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id")
    )
    account: Mapped["Account"] = relationship(
        back_populates="trips"
    )
    user_interactions: Mapped[list["UserTripInteraction"]] = relationship(
        back_populates="trip",
        cascade="all, delete-orphan")
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="trip",
        cascade="all, delete-orphan")
    files: Mapped[list["TripFile"]] = relationship(
        back_populates="trip",
        cascade="all, delete-orphan")
