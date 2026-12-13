"""Event table."""
from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base, UTCDateTime


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    venue: Mapped[str]
    category: Mapped[str]
    starts_at: Mapped[datetime] = mapped_column(UTCDateTime)
    ticket_price_cents: Mapped[int]
    seats_available: Mapped[int]
