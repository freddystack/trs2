from sqlalchemy import String, Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey
from enums.global_enums import FileTypes


class TripFile(Base):
    __tablename__ = "trip_files"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_path: Mapped[str] = mapped_column(String(500))
    type: Mapped[FileTypes] = mapped_column(
        SQLAlchemyEnum(FileTypes, name="trip_files_type"),
        default=FileTypes.UNASSIGNED,
        nullable=False
    )
    created_at: Mapped[str] = mapped_column(String(150))
    updated_at: Mapped[str] = mapped_column(String(150))
    deleted_at: Mapped[str] = mapped_column(String(150))
    
    #? relationships
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id")
    )
    trip: Mapped["Trip"] = relationship(
        back_populates="trip_files"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="trip_files", 
        cascade="all, delete-orphan")
    user_interactions: Mapped[list["UserTripInteraction"]] = relationship(
        back_populates="trip_files", 
        cascade="all, delete-orphan")