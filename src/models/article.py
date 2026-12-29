"""Article ORM model, mapped onto the `Article` table (MySQL)."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    Enum,
    FetchedValue,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.db.types import AwareDateTime
from src.models.enums import ArticleCategory, ArticleStatus


class Article(Base):
    # PascalCase — MySQL table names are case-sensitive on Linux, and a
    # separate lowercase `article` table exists in the same database.
    __tablename__ = "Article"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(Text, default="Untitled")
    description: Mapped[str] = mapped_column(Text, default="")
    slug: Mapped[str] = mapped_column(String(255), unique=True)
    category: Mapped[ArticleCategory] = mapped_column(
        Enum(
            ArticleCategory,
            name="ArticleCategory",
            native_enum=True,
            create_type=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        default=ArticleCategory.BLOG,
    )
    html_content: Mapped[str] = mapped_column(Text, default="")
    article_status: Mapped[ArticleStatus] = mapped_column(
        Enum(
            ArticleStatus,
            name="ArticleStatus",
            native_enum=True,
            create_type=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        default=ArticleStatus.DRAFT,
    )
    # Timezone-aware. See `AwareDateTime`.
    published_at: Mapped[datetime | None] = mapped_column(AwareDateTime(), default=None)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    # No `onupdate` and no trigger: the write is explicit, in
    # `services.articles.update`, so it can be conditional on something having
    # actually changed. `onupdate` would fire on every flush that touched the
    # row, including one that set every column to the value it already held.
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())

    # Loose reference to User.id, which is an Int. Stored as text by the source
    # schema, so there is no ForeignKey here on purpose.
    author_id: Mapped[str | None] = mapped_column(Text, default=None)
    author_name: Mapped[str | None] = mapped_column(Text, default=None)

    instagram_post_url: Mapped[list[Any]] = mapped_column(JSON, default=list)
    youtube_video_url: Mapped[list[Any]] = mapped_column(JSON, default=list)
    faq: Mapped[list[Any]] = mapped_column(JSON, default=list)
    links: Mapped[list[Any]] = mapped_column(JSON, default=list)
    cover_image_url: Mapped[str | None] = mapped_column(Text, default=None)

    search_keyword: Mapped[list[str]] = mapped_column(JSON, default=list)
    meta_title: Mapped[str | None] = mapped_column(String(60), default=None)
    meta_description: Mapped[str | None] = mapped_column(String(160), default=None)

    # Structured facts. All optional: most categories have only some of them,
    # and articles written before these columns existed have none.
    total_posts: Mapped[int | None] = mapped_column(Integer, default=None)
    qualification: Mapped[str | None] = mapped_column(String(160), default=None)
    location: Mapped[str | None] = mapped_column(String(120), default=None)
    apply_start_date: Mapped[date | None] = mapped_column(Date, default=None)
    apply_last_date: Mapped[date | None] = mapped_column(Date, default=None)
    last_date_tentative: Mapped[bool] = mapped_column(Boolean, default=False)
    # `[{"label": "Written exam", "date": "2026-11-21"}]`, oldest first.
    key_dates: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list)

    # GENERATED ALWAYS ... STORED, so it refreshes on every title change.
    # Mapped so search can read it; never written.
    title_normalized: Mapped[str | None] = mapped_column(
        Text, server_default=FetchedValue()
    )
