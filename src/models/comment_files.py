from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey



class CommentFile(Base):
    __tablename__ = "comment_files"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_path: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[str] = mapped_column(String(150))
    updated_at: Mapped[str] = mapped_column(String(150))
    deleted_at: Mapped[str] = mapped_column(String(150))
    
    #? relationships
    comment_id: Mapped[int] = mapped_column(
        ForeignKey("comments.id")
    )
    comment: Mapped["Comment"] = relationship(
        back_populates="comment_files"
    )