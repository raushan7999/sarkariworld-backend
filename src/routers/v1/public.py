"""Public, anonymous, read-only content.

Only `published` articles are ever exposed here.

Route order is load-bearing: the literal paths must be declared before
`/{category}` and `/{slug}`, or the catch-alls swallow them. FastAPI matches in
declaration order, so moving a route up or down changes behaviour.
"""

from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request, Response, status

from src.constants.article import (
    CATEGORY_LABELS,
    CATEGORY_SLUGS,
    CLOSING_MAX_DAYS,
    LATEST_MAX,
    SEARCH_QUERY_MAX,
    SITEMAP_MAX_ROWS,
)
from src.dependencies import SessionDep
from src.exceptions import NotFoundError
from src.schemas.article import (
    ArticleCard,
    CalendarEvent,
    CategoryItem,
    CategoryPage,
    PublicArticle,
    SearchResponse,
    SitemapEntry,
    SitemapResponse,
)
from src.schemas.common import PUBLIC_RESPONSES
from src.schemas.pagination import public_page_params
from src.schemas.site import ReportAccepted, ReportCreate, SiteContent
from src.services import articles, site
from src.utils.logger import get_logger
from src.utils.slugs import category_slug_to_enum

logger = get_logger(__name__)


def _cache_briefly(request: Request, response: Response) -> None:
    """Let browsers and the app reuse public content for a minute.

    The same for every reader, and as fresh as the website's own pages. Errors
    are built by the exception handlers, so they never carry this header.
    """
    if request.method == "GET":
        response.headers["Cache-Control"] = "public, max-age=60"


router = APIRouter(
    tags=["public"],
    responses=PUBLIC_RESPONSES,
    dependencies=[Depends(_cache_briefly)],
)


@router.get("/category", summary="List categories")
async def list_categories() -> list[CategoryItem]:
    """The fixed category taxonomy, for building navigation."""
    return [
        CategoryItem(slug=slug, name=CATEGORY_LABELS[slug]) for slug in CATEGORY_SLUGS
    ]


@router.get("/search", summary="Search published articles")
async def search(
    session: SessionDep,
    q: Annotated[str, Query(min_length=1, max_length=SEARCH_QUERY_MAX)],
) -> SearchResponse:
    """Fuzzy title search. Typo-tolerant; a query under 2 characters returns none."""
    rows = await articles.search_published(session, q)
    logger.info("search_submit", query_length=len(q), results=len(rows))
    return SearchResponse(
        query=q.strip(),
        total=len(rows),
        articles=[ArticleCard.model_validate(row) for row in rows],
    )


@router.get("/sitemap", summary="Every published article, for sitemap builds")
async def sitemap(session: SessionDep) -> SitemapResponse:
    """Slug and dates for every published article, newest first.

    One request instead of paging the whole catalogue category by category, and
    four columns instead of whole article cards — a sitemap needs a URL and a
    modification date, nothing more.

    Capped at `SITEMAP_MAX_ROWS`, which is the sitemaps protocol's own 50,000
    URL limit. `truncated` says whether the cap was hit, so a client can fail
    loudly rather than publish a partial sitemap and never notice.
    """
    rows = await articles.list_for_sitemap(session, limit=SITEMAP_MAX_ROWS)
    total = await articles.count_published(session)
    return SitemapResponse(
        total=total,
        truncated=total > len(rows),
        articles=[SitemapEntry.model_validate(row) for row in rows],
    )


@router.get("/latest", summary="Newest articles across every category")
async def latest(
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=LATEST_MAX)] = 15,
) -> list[ArticleCard]:
    """One request instead of one per category."""
    rows = await articles.find_latest(session, limit)
    return [ArticleCard.model_validate(row) for row in rows]


@router.get("/closing", summary="Articles whose last date is near")
async def closing(
    session: SessionDep,
    days: Annotated[int, Query(ge=1, le=CLOSING_MAX_DAYS)] = 7,
) -> list[ArticleCard]:
    """Last date within `days` days, today included, soonest first."""
    rows = await articles.find_closing(session, days=days)
    return [ArticleCard.model_validate(row) for row in rows]


@router.get("/calendar", summary="Last dates, exams and other dated events")
async def calendar(
    session: SessionDep,
    date_from: Annotated[date, Query(alias="from")],
    date_to: Annotated[date, Query(alias="to")],
) -> list[CalendarEvent]:
    """Events between two days, inclusive. The window is capped, not rejected."""
    rows = await articles.find_calendar(session, date_from, date_to)
    return [CalendarEvent.model_validate(row) for row in rows]


@router.get("/site", summary="Home page order, notices and adverts")
async def site_content(session: SessionDep) -> SiteContent:
    """What staff have set in the console, with defaults for anything unset."""
    return await site.get_content(session)


@router.get("/{category}", summary="List articles in a category")
async def list_category(
    category: str,
    session: SessionDep,
    sort: Annotated[Literal["newest", "closing"], Query()] = "newest",
    page: Annotated[int | None, Query(ge=1)] = None,
    per_page: Annotated[int | None, Query(ge=1)] = None,
) -> CategoryPage:
    """One page of published articles.

    `sort=closing` puts the nearest last date first and closed jobs at the end.

    404 for an unknown category slug. The source falls through to the article
    detail route here; an explicit 404 is clearer and the client can retry
    against `/{slug}`.
    """
    resolved = category_slug_to_enum(category)
    if resolved is None:
        raise NotFoundError(f"Unknown category: {category}")

    params = public_page_params(page, per_page)
    rows, total = await articles.find_category_page(
        session, resolved, limit=params.per_page, offset=params.offset, sort=sort
    )

    total_pages = params.total_pages(total)
    has_more = params.page < total_pages
    return CategoryPage(
        category=category,
        page=params.page,
        per_page=params.per_page,
        total=total,
        total_pages=total_pages,
        has_more=has_more,
        next_page=params.page + 1 if has_more else None,
        articles=[ArticleCard.model_validate(row) for row in rows],
    )


@router.get("/article/{slug}", summary="Article detail")
async def get_article(slug: str, session: SessionDep) -> PublicArticle:
    """Full detail for one published article.

    Namespaced under `/article/` rather than sitting at the root: a bare
    `/{slug}` catch-all cannot coexist with `/{category}` without one
    shadowing the other.
    """
    article = await articles.find_published_by_slug(session, slug)
    if article is None:
        raise NotFoundError(f"Article not found: {slug}")

    logger.info("article_open", slug=slug)
    return PublicArticle.model_validate(article)


@router.post(
    "/article/{slug}/report",
    status_code=status.HTTP_201_CREATED,
    summary="Report a mistake in an article",
)
async def report_article(
    slug: str, payload: ReportCreate, session: SessionDep
) -> ReportAccepted:
    """Anonymous. Stores the message and nothing about who sent it."""
    article = await articles.find_published_by_slug(session, slug)
    if article is None:
        raise NotFoundError(f"Article not found: {slug}")
    await site.create_report(session, article.id, payload.message)
    logger.info("article_report", slug=slug)
    return ReportAccepted()
