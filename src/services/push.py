"""Push notifications through Firebase Cloud Messaging (HTTP v1).

Topics are the app's contract: `all`, `category-{slug}`, and `post-{slug}` for
devices that saved that article. The `slug` in the data payload is what the app
opens on a tap.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import anyio.to_thread
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account
from requests import RequestException

from src.config import settings
from src.exceptions import NotConfiguredError, UpstreamError
from src.models.enums import NotificationAudience
from src.utils.logger import get_logger

logger = get_logger(__name__)

_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
_TIMEOUT_SECONDS = 15


def is_configured() -> bool:
    path = settings.fcm_service_account_file
    return bool(path) and Path(str(path)).is_file()


def topic_for(audience: NotificationAudience, *, slug: str, category_slug: str) -> str:
    if audience is NotificationAudience.ALL:
        return "all"
    if audience is NotificationAudience.CATEGORY:
        return f"category-{category_slug}"
    return f"post-{slug}"


def build_message(
    topic: str, *, title: str, body: str, slug: str, category_slug: str
) -> dict[str, Any]:
    return {
        "message": {
            "topic": topic,
            "notification": {"title": title, "body": body},
            "data": {"slug": slug, "category": category_slug},
            "android": {"priority": "high"},
        }
    }


@lru_cache(maxsize=1)
def _client() -> tuple[AuthorizedSession, str]:
    credentials = service_account.Credentials.from_service_account_file(  # type: ignore[no-untyped-call]
        settings.fcm_service_account_file, scopes=[_SCOPE]
    )
    return AuthorizedSession(credentials), str(credentials.project_id)  # type: ignore[no-untyped-call]


def _send_sync(message: dict[str, Any]) -> None:
    try:
        client, project_id = _client()
        response = client.post(
            f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send",
            json=message,
            timeout=_TIMEOUT_SECONDS,
        )
    except (GoogleAuthError, RequestException, OSError, ValueError) as exc:
        logger.warning("push_failed", error=type(exc).__name__)
        raise UpstreamError("Firebase could not be reached.") from exc
    if response.status_code != 200:
        logger.warning("push_rejected", status=response.status_code)
        raise UpstreamError("Firebase did not accept the notification.")


async def send(message: dict[str, Any]) -> None:
    """Send one message. google-auth is synchronous, so it runs in a thread."""
    if not is_configured():
        raise NotConfiguredError("Notifications are not set up on the server yet.")
    await anyio.to_thread.run_sync(_send_sync, message)
