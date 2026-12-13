"""Database base class for all ORM models, plus shared column types."""
from datetime import UTC, datetime

from sqlalchemy import DateTime, MetaData
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import TypeDecorator


# Every unique=True column gets a predictable name, e.g. uq_events_code. Postgres
# reports that name on a violation; see repositories/unique_violations.py.
UNIQUE_CONSTRAINT_NAME = "uq_%(table_name)s_%(column_0_name)s"


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={"uq": UNIQUE_CONSTRAINT_NAME})


class UTCDateTime(TypeDecorator[datetime]):
    """Stores times as UTC and always hands them back timezone-aware.

    SQLite has no timezone support and returns naive datetimes; without this,
    an event created at 19:00Z would come back as a bare 19:00.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return value.astimezone(UTC).replace(tzinfo=None) if value is not None else None

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return value.replace(tzinfo=UTC) if value is not None else None
