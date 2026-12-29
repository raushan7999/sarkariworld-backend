"""Site settings, push topics, article facts. No database needed."""

import pytest
from pydantic import ValidationError

from src.constants.site import AD_SLOTS, HOME_SECTIONS
from src.models.enums import NotificationAudience
from src.schemas.article import ArticleUpdate
from src.schemas.site import SiteSettings, SocialLinks, SponsorCreate
from src.services import push
from src.services.article_writes import build_article_data
from src.services.articles import event_kind


def test_stored_section_order_gains_new_sections_and_loses_repeats() -> None:
    settings = SiteSettings.model_validate(
        {
            "home_sections": [
                {"key": "scholarships", "enabled": False},
                {"key": "newest-jobs", "enabled": True},
                {"key": "scholarships", "enabled": False},
            ]
        }
    )
    keys = [section.key for section in settings.home_sections]
    assert keys[:2] == ["scholarships", "newest-jobs"]
    assert sorted(keys) == sorted(HOME_SECTIONS)


def test_paid_places_are_off_until_switched_on() -> None:
    assert SiteSettings().ad_slots == dict.fromkeys(AD_SLOTS, False)


def test_links_must_be_http() -> None:
    assert SocialLinks(telegram="").telegram == ""
    with pytest.raises(ValidationError):
        SocialLinks(telegram="javascript:alert(1)")


def test_sponsor_dates_must_be_in_order() -> None:
    with pytest.raises(ValidationError):
        SponsorCreate.model_validate(
            {
                "name": "A",
                "slot": "web-list",
                "url": "https://example.com",
                "start_date": "2026-10-10",
                "end_date": "2026-10-09",
            }
        )


@pytest.mark.parametrize(
    ("audience", "topic"),
    [
        (NotificationAudience.ALL, "all"),
        (NotificationAudience.CATEGORY, "category-latest-job"),
        (NotificationAudience.SAVED, "post-a-job"),
    ],
)
def test_push_topics_match_the_app(audience: NotificationAudience, topic: str) -> None:
    assert push.topic_for(audience, slug="a-job", category_slug="latest-job") == topic


@pytest.mark.parametrize(
    ("label", "kind"),
    [
        ("Written exam", "exam"),
        ("Phase-I exam", "exam"),
        ("Tier 1 begins", "exam"),
        ("Admit card for the exam", "other"),
        ("Exam city slip", "other"),
        ("Correction closes", "other"),
        ("Merit list", "other"),
    ],
)
def test_event_kind(label: str, kind: str) -> None:
    assert event_kind(label) == kind


def test_last_date_cannot_precede_the_start() -> None:
    with pytest.raises(ValidationError):
        ArticleUpdate.model_validate(
            {"apply_start_date": "2026-10-10", "apply_last_date": "2026-10-01"}
        )


def test_facts_are_normalised_and_partial() -> None:
    body = ArticleUpdate.model_validate(
        {
            "qualification": "  Any   graduate ",
            "location": "",
            "key_dates": [
                {"label": "Exam", "date": "2026-12-01"},
                {"label": " Fee  closes ", "date": "2026-10-01"},
                {"label": "Exam", "date": "2026-12-01"},
            ],
        }
    )
    assert build_article_data(body.model_dump(exclude_unset=True)) == {
        "qualification": "Any graduate",
        "location": None,
        "key_dates": [
            {"label": "Fee closes", "date": "2026-10-01"},
            {"label": "Exam", "date": "2026-12-01"},
        ],
    }
