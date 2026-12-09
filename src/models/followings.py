from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db_context import Base
from sqlalchemy import String, ForeignKey


class Following(Base):
    __tablename__ = "followings"

    id: Mapped[int] = mapped_column(primary_key=True)
    
    #? relationships
    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id")
    )
    account: Mapped["Account"] = relationship(
        back_populates="followings"
    )
    following_at: Mapped[str] = mapped_column(String(150))