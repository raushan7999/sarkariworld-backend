"""Home page, adverts, sponsors, reader reports and notifications.

Editors may read everything here and close reports. Whatever changes what every
reader sees, or reaches their phones, is for admins.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.dependencies import AuthedUser, SessionDep, require_role
from src.exceptions import NotFoundError
from src.models.enums import UserRole
from src.models.user import User
from src.schemas.site import (
    NotificationCreate,
    NotificationItem,
    NotificationList,
    ReportItem,
    ReportUpdate,
    SiteSettings,
    SiteSettingsUpdate,
    SponsorCreate,
    SponsorItem,
)
from src.services import articles, push, site
from src.utils.logger import get_logger
from src.utils.slugs import category_enum_to_slug

logger = get_logger(__name__)

router = APIRouter(tags=["admin:site"])

AdminUser = Annotated[User, Depends(require_role(UserRole.ADMIN))]


@router.get("/site", summary="Home page and advert settings")
async def get_site(session: SessionDep) -> SiteSettings:
    return await site.get_settings(session)


@router.put("/site", summary="Change home page and advert settings")
async def update_site(
    payload: SiteSettingsUpdate, session: SessionDep, actor: AdminUser
) -> SiteSettings:
    """Partial: only the keys sent are changed."""
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    result = await site.update_settings(session, changes)
    logger.info("admin_site_update", keys=sorted(changes), user_id=actor.id)
    return result


@router.get("/sponsors", summary="List sponsors")
async def list_sponsors(session: SessionDep) -> list[SponsorItem]:
    rows = await site.list_sponsors(session)
    return [SponsorItem.model_validate(row) for row in rows]


@router.post("/sponsors", status_code=status.HTTP_201_CREATED, summary="Add a sponsor")
async def create_sponsor(
    payload: SponsorCreate, session: SessionDep, _: AdminUser
) -> SponsorItem:
    sponsor = await site.create_sponsor(session, payload.model_dump())
    logger.info("admin_sponsor_create", sponsor_id=sponsor.id)
    return SponsorItem.model_validate(sponsor)


@router.delete(
    "/sponsors/{sponsor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a sponsor",
)
async def delete_sponsor(sponsor_id: int, session: SessionDep) -> None:
    if not await site.delete_sponsor(session, sponsor_id):
        raise NotFoundError("Sponsor not found.")
    logger.info("admin_sponsor_delete", sponsor_id=sponsor_id)


@router.get("/reports", summary="Mistakes reported by readers")
async def list_reports(session: SessionDep) -> list[ReportItem]:
    rows = await site.list_reports(session)
    return [ReportItem.model_validate(row) for row in rows]


@router.patch("/reports/{report_id}", summary="Close or reopen a report")
async def update_report(
    report_id: int, payload: ReportUpdate, session: SessionDep
) -> ReportUpdate:
    if not await site.set_report_closed(session, report_id, closed=payload.closed):
        raise NotFoundError("Report not found.")
    return payload


@router.get("/notifications", summary="Sent notifications")
async def list_notifications(session: SessionDep) -> NotificationList:
    rows = await site.list_notifications(session)
    return NotificationList(
        can_send=push.is_configured(),
        items=[NotificationItem.model_validate(row) for row in rows],
    )


@router.post(
    "/notifications",
    status_code=status.HTTP_201_CREATED,
    summary="Send a notification to the app",
)
async def send_notification(
    payload: NotificationCreate,
    session: SessionDep,
    actor: AuthedUser,
    _: AdminUser,
) -> NotificationItem:
    """Logged only once Firebase has accepted it. It cannot be taken back."""
    article = await articles.find_published_by_slug(session, payload.slug)
    if article is None:
        raise NotFoundError("Only a live post can be sent.")
    category_slug = category_enum_to_slug(article.category)
    await push.send(
        push.build_message(
            push.topic_for(
                payload.audience, slug=article.slug, category_slug=category_slug
            ),
            title=payload.title,
            body=payload.body,
            slug=article.slug,
            category_slug=category_slug,
        )
    )
    row = await site.log_notification(
        session, {**payload.model_dump(), "sent_by": actor.id}
    )
    logger.info("admin_notification_sent", slug=article.slug, user_id=actor.id)
    return NotificationItem.model_validate(row)
