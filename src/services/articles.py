"""Article queries.

All database access for articles lives here; routers deal in HTTP and Pydantic.
Only `published` rows are ever returned by the public helpers.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import ColumnElement, Date, Select, and_, case, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.constants.article import (
    SEARCH_QUERY_MAX,
    SEARCH_RESULT_MAX,
    SITEMAP_MAX_ROWS,
)
from src.models.article import Article
from src.models.enums import ArticleCategory, ArticleStatus
from src.utils.dates import ist_day_bounds, now_ist
from src.utils.slugs import category_enum_to_slug

_NON_ALNUM = re.compile(r"[^a-z0-9 ]+")
_WHITESPACE = re.compile(r"\s+")

# Search used to be one Postgres query built on tsvector and pg_trgm. MySQL has
# neither, and its FULLTEXT index has no typo tolerance, so the ranking now
# runs here, over the titles of the published catalogue (a few hundred rows,
# a few kilobytes). The three legs and the ordering are the ones the SQL had:
#
#   exact     every query word appears as a word in the title (was: tsvector @@)
#   fuzzy     pg_trgm `word_similarity`, reimplemented below, >= 0.6 (was: <%)
#   substring the normalised query occurs in `title_normalized` (was: ILIKE)
#
# The full rows are then loaded by id for the winners only.

# pg_trgm's default `word_similarity_threshold`, which `<%` compared against.
_FUZZY_THRESHOLD = 0.6
_CANDIDATE_LIMIT = 200
_WORD = re.compile(r"\w+")
_TRIGRAM_WORD = re.compile(r"[a-z0-9]+")
# ts_rank() of a match against a one-word and a multi-word AND query, which is
# what `exact_score` contributed to the blended score.
_EXACT_SCORE_SINGLE = 0.0607927
_EXACT_SCORE_MULTI = 0.0991032

_title_trigram_cache: dict[str, list[str]] = {}


def _word_trigrams(text_value: str) -> list[str]:
    """pg_trgm's trigrams, in order: each word padded as '  word '."""
    trigrams: list[str] = []
    for word in _TRIGRAM_WORD.findall(text_value):
        padded = f"  {word} "
        trigrams.extend(padded[i : i + 3] for i in range(len(padded) - 2))
    return trigrams


def _title_trigrams(title_normalized: str) -> list[str]:
    cached = _title_trigram_cache.get(title_normalized)
    if cached is None:
        if len(_title_trigram_cache) > 20_000:
            _title_trigram_cache.clear()
        cached = _title_trigram_cache[title_normalized] = _word_trigrams(
            title_normalized
        )
    return cached


def _word_similarity(query_trigrams: set[str], title_trigrams: list[str]) -> float:
    """pg_trgm `word_similarity(query, title)`.

    The best similarity between the query's trigram set and any contiguous
    extent of the title's trigram sequence, where similarity is
    shared / (query trigrams + extent trigrams - shared).
    """
    query_size = len(query_trigrams)
    if not query_size or not title_trigrams:
        return 0.0
    if query_trigrams.isdisjoint(title_trigrams):
        return 0.0
    best = 0.0
    length = len(title_trigrams)
    # An extent wider than this cannot beat one that is exactly the query.
    max_extent = query_size * 3
    for begin in range(length):
        if title_trigrams[begin] not in query_trigrams:
            continue  # starting on a non-shared trigram only adds to the divisor
        seen: set[str] = set()
        shared = 0
        for position in range(begin, min(length, begin + max_extent)):
            trigram = title_trigrams[position]
            if trigram in seen:
                continue
            seen.add(trigram)
            if trigram in query_trigrams:
                shared += 1
                score = shared / (query_size + len(seen) - shared)
                if score > best:
                    best = score
                    if best >= 1.0:
                        return best
    return best


def _normalise_query(query: str) -> str:
    """Mirror the `title_normalized` column expression so comparisons line up."""
    lowered = query.lower()
    return _WHITESPACE.sub(" ", _NON_ALNUM.sub(" ", lowered)).strip()


async def search_published(
    session: AsyncSession, query: str, limit: int = SEARCH_RESULT_MAX
) -> list[Article]:
    """Fuzzy search over published articles. Returns [] for a too-short query."""
    trimmed = str(query or "").strip()[:SEARCH_QUERY_MAX]
    # Single-character queries match too much to be useful.
    if len(trimmed) < 2:
        return []

    normalized = _normalise_query(trimmed)
    if not normalized:
        return []
    limit = max(1, min(limit, SEARCH_RESULT_MAX))

    query_words = _WORD.findall(trimmed.lower())
    tokens = normalized.split(" ")
    query_trigrams = set(_word_trigrams(normalized))
    exact_score = _EXACT_SCORE_MULTI if len(query_words) > 1 else _EXACT_SCORE_SINGLE

    titles = await session.execute(
        select(
            Article.id, Article.title, Article.title_normalized, Article.published_at
        ).where(Article.article_status == ArticleStatus.PUBLISHED)
    )

    candidates: list[tuple[Any, ...]] = []
    for article_id, title, title_normalized, published_at in titles:
        title_normalized = title_normalized or ""
        title_words = set(_WORD.findall((title or "").lower()))
        exact_hit = bool(query_words) and all(w in title_words for w in query_words)
        substr_hit = normalized in title_normalized
        fuzzy_score = _word_similarity(
            query_trigrams, _title_trigrams(title_normalized)
        )
        if not (exact_hit or substr_hit or fuzzy_score >= _FUZZY_THRESHOLD):
            continue
        token_hits = sum(1 for token in tokens if token in title_normalized)
        blended = (exact_score if exact_hit else 0.0) * 0.65 + fuzzy_score * 0.35
        candidates.append(
            (
                article_id,
                exact_hit,
                substr_hit,
                token_hits,
                blended,
                fuzzy_score,
                published_at,
            )
        )

    # The SQL capped its candidate set before the final ranking; keep that.
    candidates.sort(key=lambda row: (row[1], row[2]), reverse=True)
    candidates = candidates[:_CANDIDATE_LIMIT]
    candidates.sort(
        key=lambda row: (
            row[2],
            row[3],
            row[4],
            row[5],
            # published_at DESC NULLS LAST
            row[6] is not None,
            row[6].timestamp() if row[6] is not None else 0.0,
        ),
        reverse=True,
    )
    ranked_ids = [row[0] for row in candidates[:limit]]
    if not ranked_ids:
        return []

    rows = await session.execute(select(Article).where(Article.id.in_(ranked_ids)))
    by_id = {article.id: article for article in rows.scalars()}
    return [by_id[article_id] for article_id in ranked_ids if article_id in by_id]


def _published() -> Select[tuple[Article]]:
    return select(Article).where(Article.article_status == ArticleStatus.PUBLISHED)


async def find_published_by_slug(session: AsyncSession, slug: str) -> Article | None:
    result = await session.execute(_published().where(Article.slug == slug))
    return result.scalar_one_or_none()


async def find_category_page(
    session: AsyncSession, category: ArticleCategory, *, limit: int, offset: int
) -> tuple[list[Article], int]:
    """One page of published articles in a category, newest first."""
    statement = _published().where(Article.category == category)

    total = await session.scalar(select(func.count()).select_from(statement.subquery()))
    result = await session.execute(
        # `published_at` is not unique -- many articles share a timestamp to
        # the second -- so `id` breaks the tie. Without it, paging can repeat
        # one article on two pages and silently skip another.
        statement.order_by(Article.published_at.desc(), Article.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all()), int(total or 0)


async def list_for_sitemap(
    session: AsyncSession, limit: int = SITEMAP_MAX_ROWS
) -> list[dict[str, Any]]:
    """Every published article as `{slug, category, published_at, updated_at}`.

    Four columns, not whole rows: a sitemap needs a URL and a modification date,
    and selecting `description` and `html_content` for the whole catalogue to
    throw them away is most of the cost of building one.

    Newest first, so a client that does hit the limit keeps the articles most
    worth having in the index.
    """
    result = await session.execute(
        select(
            Article.slug,
            Article.category,
            Article.published_at,
            Article.updated_at,
        )
        .where(Article.article_status == ArticleStatus.PUBLISHED)
        .order_by(Article.published_at.desc(), Article.id.desc())
        .limit(limit)
    )
    return [
        {
            "slug": row.slug,
            "category": category_enum_to_slug(row.category),
            "published_at": row.published_at,
            "updated_at": row.updated_at,
        }
        for row in result
    ]


async def count_published(session: AsyncSession) -> int:
    """Total published articles, so the sitemap route can report truncation."""
    return int(
        await session.scalar(
            select(func.count())
            .select_from(Article)
            .where(Article.article_status == ArticleStatus.PUBLISHED)
        )
        or 0
    )


# --- Admin -------------------------------------------------------------------


async def find_by_slug(session: AsyncSession, slug: str) -> Article | None:
    """Any status — admin callers see drafts and archived rows."""
    result = await session.execute(select(Article).where(Article.slug == slug))
    return result.scalar_one_or_none()


async def slug_exists(
    session: AsyncSession, slug: str, *, except_id: int | None = None
) -> bool:
    statement = select(Article.id).where(Article.slug == slug)
    if except_id is not None:
        statement = statement.where(Article.id != except_id)
    return await session.scalar(statement) is not None


async def find_for_admin_page(
    session: AsyncSession,
    *,
    query: str | None,
    category: ArticleCategory | None,
    status: ArticleStatus | None,
    date_field: str,
    date_from: str | None,
    date_to: str | None,
    limit: int,
    offset: int,
) -> tuple[list[Article], int]:
    """Filtered admin listing across every status."""
    statement = select(Article)

    if query:
        pattern = f"%{query.strip()}%"
        statement = statement.where(
            or_(Article.title.ilike(pattern), Article.slug.ilike(pattern))
        )
    # The source compares a hyphenated slug against underscore enum values here
    # and silently drops the filter; callers pass a converted enum instead.
    if category is not None:
        statement = statement.where(Article.category == category)
    if status is not None:
        statement = statement.where(Article.article_status == status)

    column = Article.updated_at if date_field == "updated_at" else Article.created_at
    if date_from:
        statement = statement.where(column >= ist_day_bounds(date_from)[0])
    if date_to:
        statement = statement.where(column < ist_day_bounds(date_to)[1])

    total = await session.scalar(select(func.count()).select_from(statement.subquery()))
    result = await session.execute(
        statement.order_by(column.desc(), Article.id.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().all()), int(total or 0)


async def find_recent_for_admin(session: AsyncSession, limit: int) -> list[Article]:
    result = await session.execute(
        select(Article)
        .order_by(Article.created_at.desc(), Article.id.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


def _count_where(*conditions: ColumnElement[bool]) -> ColumnElement[int]:
    """`COUNT(*) FILTER (WHERE ...)`, which MySQL lacks, as COUNT(CASE ...)."""
    return func.count(case((and_(*conditions), 1)))


# A draft nobody has touched in this long is backlog, not work in progress.
STALE_DRAFT_DAYS = 30
# The window the dashboard's "recent activity" counters cover.
ACTIVITY_WINDOW_DAYS = 7


async def get_admin_stats(session: AsyncSession) -> dict[str, int]:
    """Counters for the dashboard's KPI row.

    Deliberately one round trip of cheap aggregates: this is the first thing
    the console renders, so it must not wait on the heavier breakdowns below.
    """
    now = now_ist()
    activity_since = now - timedelta(days=ACTIVITY_WINDOW_DAYS)
    stale_before = now - timedelta(days=STALE_DRAFT_DAYS)
    published = Article.article_status == ArticleStatus.PUBLISHED
    draft = Article.article_status == ArticleStatus.DRAFT

    row = (
        await session.execute(
            select(
                func.count().label("total"),
                _count_where(published).label("published"),
                _count_where(draft).label("draft"),
                _count_where(Article.article_status == ArticleStatus.ARCHIVED).label(
                    "archived"
                ),
                # A subset of `published`, not a fourth status: the row is
                # published but dated forward, so the public site has not
                # surfaced it yet.
                _count_where(published, Article.published_at > now).label("scheduled"),
                _count_where(draft, Article.updated_at < stale_before).label(
                    "stale_drafts"
                ),
                _count_where(Article.created_at >= activity_since).label(
                    "created_recently"
                ),
                _count_where(
                    published,
                    Article.published_at >= activity_since,
                    Article.published_at <= now,
                ).label("published_recently"),
            )
        )
    ).one()

    return {
        **dict(row._mapping),
        "activity_window_days": ACTIVITY_WINDOW_DAYS,
        "stale_draft_days": STALE_DRAFT_DAYS,
    }


async def get_category_breakdown(session: AsyncSession) -> list[dict[str, Any]]:
    """Article counts per category, split by workflow status.

    The editorial question this answers is "where is the backlog?" — a
    category with thirty drafts and two published rows is a different problem
    from one with neither.
    """
    rows = (
        await session.execute(
            select(
                Article.category,
                func.count().label("total"),
                _count_where(Article.article_status == ArticleStatus.PUBLISHED).label(
                    "published"
                ),
                _count_where(Article.article_status == ArticleStatus.DRAFT).label(
                    "draft"
                ),
                _count_where(Article.article_status == ArticleStatus.ARCHIVED).label(
                    "archived"
                ),
            )
            .group_by(Article.category)
            .order_by(func.count().desc())
        )
    ).all()

    return [
        {
            # Hyphenated public slug, as everywhere else on the wire.
            "category": category_enum_to_slug(category),
            "total": total,
            "published": published,
            "draft": draft,
            "archived": archived,
        }
        for category, total, published, draft, archived in rows
    ]


async def get_publishing_timeline(
    session: AsyncSession, days: int
) -> list[dict[str, Any]]:
    """Articles created and published per day, over the last `days` days.

    Days with no activity are absent from a GROUP BY, which would draw a chart
    with a missing bar rather than a zero one, so the full axis is built here
    and the counts are laid onto it.
    """
    now = now_ist()
    first_day = now.date() - timedelta(days=days - 1)
    since = datetime.combine(first_day, datetime.min.time())

    created_day = func.date(Article.created_at, type_=Date)
    created = await session.execute(
        select(created_day, func.count())
        .where(Article.created_at >= since)
        .group_by(created_day)
    )
    published_day = func.date(Article.published_at, type_=Date)
    published = await session.execute(
        select(published_day, func.count())
        .where(
            Article.article_status == ArticleStatus.PUBLISHED,
            Article.published_at >= since,
            Article.published_at <= now,
        )
        .group_by(published_day)
    )
    created_by_day = {str(day): int(count) for day, count in created}
    published_by_day = {str(day): int(count) for day, count in published}

    timeline = []
    for offset in range(days):
        day = (first_day + timedelta(days=offset)).isoformat()
        timeline.append(
            {
                "day": day,
                "created": created_by_day.get(day, 0),
                "published": published_by_day.get(day, 0),
            }
        )
    return timeline


async def create(session: AsyncSession, data: dict[str, Any]) -> Article:
    article = Article(**data)
    session.add(article)
    await session.commit()
    await session.refresh(article)
    return article


async def update(
    session: AsyncSession, article: Article, data: dict[str, Any]
) -> Article:
    """Apply a partial update, stamping `updated_at` if anything moved.

    The column has no `onupdate` and no database trigger, so until now nothing
    ever wrote it: an article edited a dozen times still reported the timestamp
    it was created with.

    The stamp is conditional on a *net* change, not on a request arriving.
    `session.is_modified` compares each attribute against its loaded value, so
    opening the editor and pressing Save without touching anything leaves the
    date alone. That distinction matters beyond tidiness: the sitemap publishes
    this column as `lastmod`, and a date that moves without the content moving
    is exactly the signal that teaches Google to stop trusting the file.
    """
    for field, value in data.items():
        setattr(article, field, value)
    if session.is_modified(article):
        article.updated_at = now_ist()
    await session.commit()
    await session.refresh(article)
    return article


async def set_status(
    session: AsyncSession, article: Article, status: ArticleStatus, *, now: datetime
) -> Article:
    """Change workflow status, stamping `published_at` on first publish.

    A no-op transition — setting `published` on something already published —
    changes nothing, so it stamps nothing.
    """
    article.article_status = status
    if status is ArticleStatus.PUBLISHED and article.published_at is None:
        article.published_at = now
    if session.is_modified(article):
        article.updated_at = now
    await session.commit()
    await session.refresh(article)
    return article


async def delete(session: AsyncSession, article: Article) -> None:
    await session.delete(article)
    await session.commit()
