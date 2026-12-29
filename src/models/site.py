"""Console-managed site content: settings, sponsors, reports, notifications."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, Date, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.models.enums import NotificationAudience


class SiteSetting(Base):
    __tablename__ = "SiteSetting"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[Any] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Sponsor(Base):
    """A business that has paid for an advert place between two dates."""

    __tablename__ = "Sponsor"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    slot: Mapped[str] = mapped_column(String(40))
    url: Mapped[str] = mapped_column(String(2048))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ArticleReport(Base):
    """A mistake a reader reported on an article."""

    __tablename__ = "ArticleReport"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # No ForeignKey, like Bookmark: the article may since have been deleted.
    article_id: Mapped[int] = mapped_column(Integer)
    message: Mapped[str] = mapped_column(String(600))
    closed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Notification(Base):
    """A push notification that Firebase accepted. Failures are not stored."""

    __tablename__ = "Notification"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(65))
    body: Mapped[str] = mapped_column(String(180))
    audience: Mapped[NotificationAudience] = mapped_column(
        Enum(
            NotificationAudience,
            name="NotificationAudience",
            native_enum=True,
            create_type=False,
            values_callable=lambda enum: [member.value for member in enum],
        )
    )
    slug: Mapped[str] = mapped_column(String(255))
    sent_by: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
