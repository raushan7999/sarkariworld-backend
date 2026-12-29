"""Bookmark ORM model, mapped onto the `Bookmark` table (MySQL)."""

from datetime import datetime

from sqlalchemy import Enum, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.models.enums import TrackerStage


class Bookmark(Base):
    __tablename__ = "Bookmark"
    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="Bookmark_user_article_unique"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # No ForeignKey: the source schema declares none, and rows may reference
    # deleted articles. Joins are done explicitly in the service layer.
    user_id: Mapped[int] = mapped_column(Integer)
    article_id: Mapped[int] = mapped_column(Integer)
    stage: Mapped[TrackerStage] = mapped_column(
        Enum(
            TrackerStage,
            name="TrackerStage",
            native_enum=True,
            create_type=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        default=TrackerStage.SAVED,
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
