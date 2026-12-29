"""Wire shapes for console-managed site content."""

from datetime import date, datetime
from typing import Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    field_validator,
    model_validator,
)

from src.constants.site import (
    AD_SLOTS,
    HOME_SECTIONS,
    HOME_SECTIONS_OFF_BY_DEFAULT,
    NOTICE_BAR_MAX,
    NOTIFICATION_BODY_MAX,
    NOTIFICATION_TITLE_MAX,
    PLAY_HEADING_MAX,
    PLAY_TEXT_MAX,
    REPORT_MESSAGE_MAX,
    REPORT_MESSAGE_MIN,
    SOCIAL_LINKS,
    SPONSOR_NAME_MAX,
)
from src.models.enums import NotificationAudience
from src.utils.dates import to_ist_iso
from src.utils.urls import valid_http_url


def _require_http_url(value: str) -> str:
    safe = valid_http_url(value)
    if safe is None:
        raise ValueError("Enter a full web address starting with https://")
    return safe


class HomeSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    enabled: bool

    @field_validator("key")
    @classmethod
    def _known(cls, value: str) -> str:
        if value not in HOME_SECTIONS:
            raise ValueError("Unknown home page section.")
        return value


def _default_sections() -> list[HomeSection]:
    return [
        HomeSection(key=key, enabled=key not in HOME_SECTIONS_OFF_BY_DEFAULT)
        for key in HOME_SECTIONS
    ]


class PlayAdvert(BaseModel):
    """The site's own advert for the Android app."""

    model_config = ConfigDict(extra="forbid")

    bar: bool = True
    heading: str = Field(
        default="Get job alerts on your phone",
        min_length=1,
        max_length=PLAY_HEADING_MAX,
    )
    text: str = Field(
        default=(
            "Get a notification when an important job, admit card or result is "
            "posted. Save jobs to read later."
        ),
        min_length=1,
        max_length=PLAY_TEXT_MAX,
    )


class SocialLinks(BaseModel):
    model_config = ConfigDict(extra="forbid")

    whatsapp: str = Field(default=SOCIAL_LINKS["whatsapp"], max_length=2048)
    telegram: str = Field(default=SOCIAL_LINKS["telegram"], max_length=2048)
    youtube: str = Field(default=SOCIAL_LINKS["youtube"], max_length=2048)
    google_play: str = Field(default=SOCIAL_LINKS["google_play"], max_length=2048)

    @field_validator("*")
    @classmethod
    def _http_only(cls, value: str) -> str:
        """An empty link hides that entry."""
        return _require_http_url(value) if value.strip() else ""


class SiteSettings(BaseModel):
    """Everything staff can set. Each field is one row in `SiteSetting`."""

    model_config = ConfigDict(extra="forbid")

    home_sections: list[HomeSection] = Field(default_factory=_default_sections)
    notice_bar: str = Field(default="", max_length=NOTICE_BAR_MAX)
    play_advert: PlayAdvert = Field(default_factory=PlayAdvert)
    # Off until a place is switched on: an empty place must not leave a gap.
    ad_slots: dict[str, bool] = Field(
        default_factory=lambda: dict.fromkeys(AD_SLOTS, False)
    )
    social_links: SocialLinks = Field(default_factory=SocialLinks)

    @field_validator("home_sections")
    @classmethod
    def _complete(cls, value: list[HomeSection]) -> list[HomeSection]:
        """Drop repeats, and append any section the stored list predates."""
        by_key = {item.key: item for item in reversed(value)}
        ordered = list(dict.fromkeys(item.key for item in value))
        missing = [item for item in _default_sections() if item.key not in by_key]
        return [by_key[key] for key in ordered] + missing

    @field_validator("ad_slots")
    @classmethod
    def _known_slots(cls, value: dict[str, bool]) -> dict[str, bool]:
        if set(value) - set(AD_SLOTS):
            raise ValueError("Unknown advert place.")
        return {slot: value.get(slot, False) for slot in AD_SLOTS}


class SiteSettingsUpdate(BaseModel):
    """Partial. Only the keys sent are changed."""

    model_config = ConfigDict(extra="forbid")

    home_sections: list[HomeSection] | None = None
    notice_bar: str | None = Field(default=None, max_length=NOTICE_BAR_MAX)
    play_advert: PlayAdvert | None = None
    ad_slots: dict[str, bool] | None = None
    social_links: SocialLinks | None = None


class PublicSponsor(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    slot: str
    url: str


class SiteContent(SiteSettings):
    """The public view: settings plus the sponsors running today."""

    sponsors: list[PublicSponsor] = Field(default_factory=list)


class SponsorCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=SPONSOR_NAME_MAX)
    slot: str
    url: str = Field(max_length=2048)
    start_date: date
    end_date: date

    @field_validator("slot")
    @classmethod
    def _known_slot(cls, value: str) -> str:
        if value not in AD_SLOTS:
            raise ValueError("Unknown advert place.")
        return value

    @field_validator("url")
    @classmethod
    def _http_only(cls, value: str) -> str:
        return _require_http_url(value)

    @model_validator(mode="after")
    def _dates_in_order(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("The last day is before the first day.")
        return self


class SponsorItem(PublicSponsor):
    id: int
    start_date: date
    end_date: date


class ReportCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(min_length=REPORT_MESSAGE_MIN, max_length=REPORT_MESSAGE_MAX)


class ReportAccepted(BaseModel):
    received: Literal[True] = True


class ReportUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    closed: bool


class ReportItem(BaseModel):
    id: int
    message: str
    closed: bool
    created_at: datetime
    # Null when the article has since been deleted.
    slug: str | None = None
    title: str | None = None

    @field_serializer("created_at")
    def _ist(self, value: datetime) -> str | None:
        return to_ist_iso(value)


class NotificationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=NOTIFICATION_TITLE_MAX)
    body: str = Field(min_length=1, max_length=NOTIFICATION_BODY_MAX)
    audience: NotificationAudience


class NotificationItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    body: str
    audience: NotificationAudience
    created_at: datetime

    @field_serializer("created_at")
    def _ist(self, value: datetime) -> str | None:
        return to_ist_iso(value)


class NotificationList(BaseModel):
    # False when the server has no Firebase credentials.
    can_send: bool
    items: list[NotificationItem]
