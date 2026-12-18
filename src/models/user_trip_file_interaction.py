from sqlalchemy import String, Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey
from enum import Enum
from enums.global_enums import InteractionTypes




class UserTripFileInteraction(Base):
    __tablename__ = "user_trips_file_interactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[InteractionTypes] = mapped_column(
        SQLAlchemyEnum(InteractionTypes, name="UserTripFileInteraction_type"),
        default=InteractionTypes.UNASSIGNED,
        nullable=False
    )
    
    #? relationships
    by_account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id")
    )
    by_account: Mapped["Account"] = relationship(
        back_populates="user_trips_file_interactions"
    )
    trip_file_id: Mapped[int] = mapped_column(
        ForeignKey("trip_files.id")
    )
    trip_file: Mapped["TripFile"] = relationship(
        back_populates="user_interactions"
    )