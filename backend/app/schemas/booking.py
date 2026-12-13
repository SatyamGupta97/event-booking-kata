"""Request/response shapes for bookings."""
from datetime import datetime

from pydantic import ConfigDict

from app.schemas.common import CamelModel, PositiveInt


class BookingRequest(CamelModel):
    # At least one: a negative count would otherwise *add* seats through the
    # conditional update.
    tickets: PositiveInt


class BookingResponse(CamelModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price_cents: int
    status: str
    booked_at: datetime


class BookedEvent(CamelModel):
    # No ticketPriceCents on purpose: the event's *current* price would sit next
    # to the booking's totalPriceCents snapshot and invite confusion.
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime


class MyBookingResponse(BookingResponse):
    event: BookedEvent
