"""Job facts, calendar, scheduling, tracker stages and site settings.

Writes clean up after themselves, like the rest of this package.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator, Callable
from datetime import timedelta
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import delete, select

from src.config import settings
from src.db.session import async_session_factory
from src.models.article import Article
from src.models.bookmark import Bookmark
from src.models.site import ArticleReport, SiteSetting, Sponsor
from src.models.user import User
from src.utils.dates import now_ist

V1 = settings.api_v1_prefix
PREFIX = "pytest-redesign-"


def day(offset: int) -> str:
    return (now_ist().date() + timedelta(days=offset)).isoformat()


@pytest.fixture(autouse=True)
async def _cleanup(_database: None) -> AsyncGenerator[None]:
    yield
    async with async_session_factory() as session:
        ids = list(
            (
                await session.execute(
                    select(Article.id).where(Article.slug.startswith(PREFIX))
                )
            ).scalars()
        )
        await session.execute(delete(Bookmark).where(Bookmark.article_id.in_(ids)))
        await session.execute(
            delete(ArticleReport).where(ArticleReport.article_id.in_(ids))
        )
        await session.execute(delete(Article).where(Article.id.in_(ids)))
        await session.execute(delete(Sponsor).where(Sponsor.name.startswith(PREFIX)))
        await session.commit()


@pytest.fixture
async def _settings_untouched(_database: None) -> AsyncGenerator[None]:
    """Put the site settings back exactly as they were."""
    async with async_session_factory() as session:
        before = {
            row.key: row.value for row in (await session.scalars(select(SiteSetting)))
        }
    yield
    async with async_session_factory() as session:
        await session.execute(delete(SiteSetting))
        session.add_all(SiteSetting(key=k, value=v) for k, v in before.items())
        await session.commit()


@pytest.fixture
def make(api: AsyncClient, admin_headers: dict[str, str]) -> Callable[..., Any]:
    async def _make(name: str, **fields: Any) -> dict[str, Any]:
        body = {
            "title": name,
            "slug": PREFIX + name,
            "category": "latest-job",
            "article_status": "published",
            **fields,
        }
        response = await api.post(f"{V1}/admin/posts", headers=admin_headers, json=body)
        assert response.status_code == 201, response.text
        return response.json()

    return _make


def mine(rows: list[dict[str, Any]]) -> list[str]:
    return [
        r["slug"].removeprefix(PREFIX) for r in rows if r["slug"].startswith(PREFIX)
    ]


async def test_closing_lists_today_through_the_window(
    api: AsyncClient, make: Callable[..., Any]
) -> None:
    await make("late", apply_last_date=day(6))
    await make("today", apply_last_date=day(0))
    await make("gone", apply_last_date=day(-1))
    await make("beyond", apply_last_date=day(7))
    rows = (await api.get(f"{V1}/closing", params={"days": 7})).json()
    assert mine(rows) == ["today", "late"]


async def test_closing_sort_puts_closed_jobs_last(
    api: AsyncClient, make: Callable[..., Any]
) -> None:
    await make("closed", apply_last_date=day(-3))
    await make("undated")
    await make("far", apply_last_date=day(20))
    await make("near", apply_last_date=day(2))
    slugs: list[str] = []
    page: int | None = 1
    while page:
        body = (
            await api.get(
                f"{V1}/latest-job",
                params={"sort": "closing", "per_page": 50, "page": page},
            )
        ).json()
        slugs += mine(body["articles"])
        page = body["next_page"]
    assert slugs == ["near", "far", "undated", "closed"]


async def test_calendar_merges_last_dates_and_key_dates(
    api: AsyncClient, make: Callable[..., Any]
) -> None:
    await make(
        "job",
        meta_title="Short",
        apply_last_date=day(3),
        last_date_tentative=True,
        key_dates=[
            {"label": "Written exam", "date": day(5)},
            {"label": "Fee closes", "date": day(4)},
            {"label": "Interview", "date": day(60)},
        ],
    )
    rows = (
        await api.get(f"{V1}/calendar", params={"from": day(0), "to": day(30)})
    ).json()
    events = [r for r in rows if r["slug"] == PREFIX + "job"]
    assert [(e["date"], e["kind"], e["tentative"]) for e in events] == [
        (day(3), "last", True),
        (day(4), "other", False),
        (day(5), "exam", False),
    ]
    assert events[0]["short_title"] == "Short"


async def test_scheduled_article_is_hidden_until_its_time(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    later = (now_ist() + timedelta(days=1)).isoformat()
    await make("scheduled", published_at=later, apply_last_date=day(2))
    slug = PREFIX + "scheduled"
    assert (await api.get(f"{V1}/article/{slug}")).status_code == 404
    window = {"from": day(0), "to": day(5)}
    for path, params in (
        ("closing", {}),
        ("calendar", window),
        ("latest", {"limit": 50}),
    ):
        rows = (await api.get(f"{V1}/{path}", params=params)).json()
        assert not mine(rows), path
    found = (await api.get(f"{V1}/search", params={"q": "scheduled"})).json()
    assert not mine(found["articles"])
    sitemap = (await api.get(f"{V1}/sitemap")).json()
    assert not mine(sitemap["articles"])

    # Staff still see it, and can tell it apart.
    staff = await api.get(f"{V1}/admin/calendar", headers=admin_headers, params=window)
    assert mine(staff.json()) == ["scheduled"]
    for flag, expected in (("true", ["scheduled"]), ("false", [])):
        listing = await api.get(
            f"{V1}/admin/posts",
            headers=admin_headers,
            params={"q": PREFIX, "scheduled": flag},
        )
        assert mine(listing.json()["items"]) == expected


async def test_facts_survive_a_partial_update(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    await make("facts", total_posts=3500, location="All India")
    response = await api.put(
        f"{V1}/admin/posts/{PREFIX}facts", headers=admin_headers, json={"title": "New"}
    )
    assert response.json()["total_posts"] == 3500
    cleared = await api.put(
        f"{V1}/admin/posts/{PREFIX}facts",
        headers=admin_headers,
        json={"total_posts": None},
    )
    assert cleared.json()["total_posts"] is None
    assert cleared.json()["location"] == "All India"


async def test_problems_explain_themselves(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    await make("stale", apply_last_date=day(-1))
    await make(
        "good",
        apply_last_date=day(5),
        description="x" * 80,
        links=[{"cta": "Apply", "url": "https://example.gov.in"}],
    )
    rows = (
        await api.get(f"{V1}/admin/analytics/problems", headers=admin_headers)
    ).json()
    assert mine(rows) == ["stale"]
    stale = next(r for r in rows if r["slug"] == PREFIX + "stale")
    assert "Last date has passed, still live" in stale["problems"]


async def test_tracker_stage_round_trip(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    await make("tracked", apply_last_date=day(4))
    slug = PREFIX + "tracked"
    stage = {"slug": slug, "stage": "applied"}
    url = f"{V1}/account/bookmarks/stage"
    missing = await api.put(url, headers=admin_headers, json=stage)
    assert missing.status_code == 404
    await api.post(
        f"{V1}/account/bookmarks/toggle", headers=admin_headers, json={"slug": slug}
    )
    assert (await api.put(url, headers=admin_headers, json=stage)).status_code == 200
    items = (await api.get(f"{V1}/account/bookmarks", headers=admin_headers)).json()
    item = next(i for i in items["items"] if i["article"]["slug"] == slug)
    assert item["stage"] == "applied"
    assert item["article"]["apply_last_date"] == day(4)


async def test_reports_reach_the_console_and_are_capped(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    await make("reported")
    url = f"{V1}/article/{PREFIX}reported/report"
    codes = [
        (await api.post(url, json={"message": "The last date is wrong"})).status_code
        for _ in range(11)
    ]
    assert codes == [201] * 10 + [429]
    rows = (await api.get(f"{V1}/admin/reports", headers=admin_headers)).json()
    report = next(r for r in rows if r["slug"] == PREFIX + "reported")
    closed = await api.patch(
        f"{V1}/admin/reports/{report['id']}",
        headers=admin_headers,
        json={"closed": True},
    )
    assert closed.json() == {"closed": True}


@pytest.mark.usefixtures("_settings_untouched")
async def test_settings_and_sponsors_reach_the_public_view(
    api: AsyncClient, admin_headers: dict[str, str]
) -> None:
    saved = await api.put(
        f"{V1}/admin/site",
        headers=admin_headers,
        json={"notice_bar": "Hello", "ad_slots": {"web-list": True}},
    )
    assert saved.status_code == 200
    for name, slot, start, end in (
        ("on", "web-list", -1, 1),
        ("later", "web-list", 1, 2),
        ("off", "web-article", -1, 1),
    ):
        created = await api.post(
            f"{V1}/admin/sponsors",
            headers=admin_headers,
            json={
                "name": PREFIX + name,
                "slot": slot,
                "url": "https://example.com",
                "start_date": day(start),
                "end_date": day(end),
            },
        )
        assert created.status_code == 201
    site = (await api.get(f"{V1}/site")).json()
    assert site["notice_bar"] == "Hello"
    names = [s["name"] for s in site["sponsors"] if s["name"].startswith(PREFIX)]
    assert names == [PREFIX + "on"]


@pytest.mark.usefixtures("_settings_untouched")
async def test_only_admins_change_what_every_reader_sees(
    api: AsyncClient, make: Callable[..., Any]
) -> None:
    from src.models.enums import UserRole
    from src.services.tokens import mint_session_token

    async with async_session_factory() as session:
        editor = await session.scalar(
            select(User).where(User.role == UserRole.EDITOR).limit(1)
        )
    if editor is None:
        pytest.skip("no editor in the database")
    token = mint_session_token(editor.id, editor.email, "editor")
    headers = {"Authorization": f"Bearer {token}"}
    assert (await api.get(f"{V1}/admin/site", headers=headers)).status_code == 200
    push = {"slug": "x", "title": "t", "body": "b", "audience": "all"}
    for method, path, body in (
        ("PUT", "site", {"notice_bar": "x"}),
        ("POST", "notifications", push),
    ):
        response = await api.request(
            method, f"{V1}/admin/{path}", headers=headers, json=body
        )
        assert response.status_code == 403


async def test_notification_without_firebase_is_refused_and_not_logged(
    api: AsyncClient,
    make: Callable[..., Any],
    admin_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "fcm_service_account_file", None)
    await make("push")
    response = await api.post(
        f"{V1}/admin/notifications",
        headers=admin_headers,
        json={
            "slug": PREFIX + "push",
            "title": "t",
            "body": "b",
            "audience": "saved",
        },
    )
    assert response.status_code == 503
    log = (await api.get(f"{V1}/admin/notifications", headers=admin_headers)).json()
    assert log["can_send"] is False
    assert not mine(log["items"])


async def test_clearing_the_date_of_a_published_post_keeps_it(
    api: AsyncClient, make: Callable[..., Any], admin_headers: dict[str, str]
) -> None:
    await make("dated")
    url = f"{V1}/admin/posts/{PREFIX}dated"
    before = (await api.get(url, headers=admin_headers)).json()["published_at"]
    assert before
    response = await api.put(url, headers=admin_headers, json={"published_at": None})
    assert response.status_code == 200
    assert response.json()["published_at"] == before


async def test_only_public_content_may_be_cached(client: AsyncClient) -> None:
    public = await client.get("/v1/latest")
    assert public.headers["cache-control"] == "public, max-age=60"
    for path in ("/v1/article/no-such-article", "/v1/auth/me", "/v1/admin/reports"):
        response = await client.get(path)
        assert "public" not in response.headers.get("cache-control", "")
