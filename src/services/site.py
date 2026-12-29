"""Settings, sponsors, reader reports and the notification log."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from pydantic import ValidationError as PydanticValidationError
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.constants.site import REPORTS_PER_ARTICLE_HOUR, REPORTS_PER_HOUR
from src.exceptions import TooManyRequestsError
from src.models.article import Article
from src.models.site import ArticleReport, Notification, SiteSetting, Sponsor
from src.schemas.site import PublicSponsor, SiteContent, SiteSettings
from src.utils.dates import now_ist
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def get_settings(session: AsyncSession) -> SiteSettings:
    """Stored settings over the defaults.

    A stored value that no longer validates is ignored rather than raised: the
    home page must not go down because a section was renamed.
    """
    rows = await session.execute(select(SiteSetting.key, SiteSetting.value))
    result = SiteSettings()
    for key, value in rows:
        if key not in SiteSettings.model_fields:
            continue
        try:
            parsed = SiteSettings.model_validate({key: value})
        except PydanticValidationError:
            logger.warning("site_setting_invalid", key=key)
            continue
        setattr(result, key, getattr(parsed, key))
    return result


async def get_content(session: AsyncSession) -> SiteContent:
    settings = await get_settings(session)
    today = now_ist().date()
    rows = await session.execute(
        select(Sponsor)
        .where(Sponsor.start_date <= today, Sponsor.end_date >= today)
        .order_by(Sponsor.id)
    )
    # A sponsor whose place is switched off must not reach a client.
    sponsors = [
        PublicSponsor.model_validate(row)
        for row in rows.scalars()
        if settings.ad_slots.get(row.slot)
    ]
    return SiteContent(**settings.model_dump(), sponsors=sponsors)


async def update_settings(
    session: AsyncSession, changes: dict[str, Any]
) -> SiteSettings:
    # Validated through the full model, so the stored value is always complete.
    parsed = SiteSettings.model_validate(changes).model_dump(mode="json")
    for key in changes:
        row = await session.get(SiteSetting, key)
        if row is None:
            session.add(SiteSetting(key=key, value=parsed[key]))
        else:
            row.value = parsed[key]
            row.updated_at = now_ist()
    await session.commit()
    return await get_settings(session)


async def list_sponsors(session: AsyncSession) -> list[Sponsor]:
    rows = await session.execute(
        select(Sponsor).order_by(Sponsor.end_date.desc(), Sponsor.id.desc())
    )
    return list(rows.scalars())


async def create_sponsor(session: AsyncSession, data: dict[str, Any]) -> Sponsor:
    sponsor = Sponsor(**data)
    session.add(sponsor)
    await session.commit()
    await session.refresh(sponsor)
    return sponsor


async def delete_sponsor(session: AsyncSession, sponsor_id: int) -> bool:
    sponsor = await session.get(Sponsor, sponsor_id)
    if sponsor is None:
        return False
    await session.delete(sponsor)
    await session.commit()
    return True


async def create_report(session: AsyncSession, article_id: int, message: str) -> None:
    since = ArticleReport.created_at >= now_ist() - timedelta(hours=1)
    total, on_article = (
        await session.execute(
            select(
                func.count(),
                func.count(case((ArticleReport.article_id == article_id, 1))),
            ).where(since)
        )
    ).one()
    if total >= REPORTS_PER_HOUR or on_article >= REPORTS_PER_ARTICLE_HOUR:
        raise TooManyRequestsError("Too many reports just now. Try again later.")
    session.add(ArticleReport(article_id=article_id, message=message))
    await session.commit()


async def list_reports(session: AsyncSession, limit: int = 200) -> list[dict[str, Any]]:
    """Open reports first, newest first within each group."""
    rows = await session.execute(
        select(ArticleReport, Article.slug, Article.title)
        .outerjoin(Article, Article.id == ArticleReport.article_id)
        .order_by(ArticleReport.closed, ArticleReport.id.desc())
        .limit(limit)
    )
    return [
        {
            "id": report.id,
            "message": report.message,
            "closed": report.closed,
            "created_at": report.created_at,
            "slug": slug,
            "title": title,
        }
        for report, slug, title in rows
    ]


async def set_report_closed(
    session: AsyncSession, report_id: int, *, closed: bool
) -> bool:
    report = await session.get(ArticleReport, report_id)
    if report is None:
        return False
    report.closed = closed
    await session.commit()
    return True


async def list_notifications(
    session: AsyncSession, limit: int = 30
) -> list[Notification]:
    rows = await session.execute(
        select(Notification).order_by(Notification.id.desc()).limit(limit)
    )
    return list(rows.scalars())


async def log_notification(session: AsyncSession, data: dict[str, Any]) -> Notification:
    notification = Notification(**data)
    session.add(notification)
    await session.commit()
    await session.refresh(notification)
    return notification
