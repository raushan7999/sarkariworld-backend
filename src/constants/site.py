"""Console-managed site content constants."""

PLAY_STORE_URL = "https://play.google.com/store/apps/details?id=com.sarkariworld.app"

# Home page sections, in their default order. The website and the app both
# render from this list, so a new key needs a renderer in each before it is
# added here.
HOME_SECTIONS: tuple[str, ...] = (
    "closing-this-week",
    "newest-jobs",
    "admit-cards-and-results",
    "calendar",
    "play-advert",
    "scholarships",
    "videos",
)
HOME_SECTIONS_OFF_BY_DEFAULT = frozenset({"videos"})

# Places a paid advert may appear.
AD_SLOTS: tuple[str, ...] = (
    "web-list",
    "web-article",
    "web-article-side",
    "web-category",
    "app-list",
    "app-article",
)

SOCIAL_LINKS: dict[str, str] = {
    "whatsapp": "https://whatsapp.com/channel/0029VbCV4kNKrWQpf5TN473P",
    "telegram": "https://t.me/sarkariworld77",
    "youtube": "https://www.youtube.com/@sarkari_world",
    "google_play": PLAY_STORE_URL,
}

NOTICE_BAR_MAX = 90
PLAY_HEADING_MAX = 50
PLAY_TEXT_MAX = 160
SPONSOR_NAME_MAX = 80
REPORT_MESSAGE_MIN = 5
REPORT_MESSAGE_MAX = 600
NOTIFICATION_TITLE_MAX = 65
NOTIFICATION_BODY_MAX = 180

# Anonymous reports are capped per article and overall, so one script cannot
# fill the table or bury the real ones.
REPORTS_PER_ARTICLE_HOUR = 10
REPORTS_PER_HOUR = 60
