"""Request/response shapes for bookings."""
from datetime import datetime

from pydantic import ConfigDict

from app.schemas.event import CamelModel


class BookingRequest(CamelModel):
    tickets: int


class BookingResponse(CamelModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price_cents: int
    status: str
    booked_at: datetime
