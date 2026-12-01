"""Column types that paper over MySQL/Postgres differences."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.engine import Dialect
from sqlalchemy.types import TypeDecorator

from src.utils.dates import IST


class AwareDateTime(TypeDecorator[datetime]):
    """A timezone-aware timestamp, stored as IST wall-clock in a DATETIME.

    MySQL's DATETIME has no offset. The columns that were `timestamptz` in
    Postgres (`Article.published_at`, `User.session_invalidated_at`) still
    need to round-trip as aware values: `tokens.is_revoked` reads a naive
    value as UTC, which would shift every sign-out by 5h30m.

    On write an aware value is converted to IST and stripped; a naive value is
    taken to be IST already, like every other timestamp in this database. On
    read the IST offset is attached back.
    """

    impl = DATETIME
    cache_ok = True

    def __init__(self, fsp: int = 6) -> None:
        super().__init__(fsp=fsp)

    def process_bind_param(self, value: Any, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is not None:
            value = value.astimezone(IST).replace(tzinfo=None)
        return value  # type: ignore[no-any-return]

    def process_result_value(self, value: Any, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        return value.replace(tzinfo=IST)  # type: ignore[no-any-return]
