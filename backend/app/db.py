"""Database base class for all ORM models, plus shared column types."""
from datetime import UTC, datetime

from sqlalchemy import DateTime, MetaData, create_engine
from sqlalchemy.engine import Dialect, Engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import TypeDecorator


# How long a SQLite connection waits for another one's write lock before failing
# with "database is locked". SQLite allows one writer at a time, so concurrent
# bookings queue here instead of erroring.
SQLITE_BUSY_TIMEOUT_SECONDS = 10


# Hosts such as Render hand out postgres:// or postgresql:// URLs. SQLAlchemy has no
# "postgres" dialect and maps plain "postgresql" to psycopg2; we ship psycopg 3.
POSTGRES_SCHEMES = ("postgres://", "postgresql://")
PSYCOPG_SCHEME = "postgresql+psycopg://"


def create_db_engine(database_url: str) -> Engine:
    """The one place engines are built, for the app and the seed script alike."""
    if database_url.startswith("sqlite"):
        return create_engine(database_url, connect_args={"timeout": SQLITE_BUSY_TIMEOUT_SECONDS})
    for scheme in POSTGRES_SCHEMES:
        if database_url.startswith(scheme):
            database_url = PSYCOPG_SCHEME + database_url.removeprefix(scheme)
    return create_engine(database_url)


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
