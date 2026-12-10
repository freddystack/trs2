from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(String(500))
    enabled: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[str] = mapped_column(String(150))
    updated_at: Mapped[str] = mapped_column(String(150))
    deleted_at: Mapped[str] = mapped_column(String(150))
    
    #? relationships
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id")
    )
    trip: Mapped["Trip"] = relationship(
        back_populates="comments"
    )
    by_account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id")
    )
    by_account: Mapped["Account"] = relationship(
        back_populates="comments"
    )
    user_interactions: Mapped[list["UserCommentInteraction"]] = relationship(
        back_populates="comment", 
        cascade="all, delete-orphan")
    comment_files: Mapped[list["CommentFile"]] = relationship(
        back_populates="comment",
        cascade="all, delete-orphan")