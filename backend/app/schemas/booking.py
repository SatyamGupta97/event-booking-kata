"""Request/response shapes for bookings."""
from datetime import datetime
from typing import Annotated

from pydantic import ConfigDict, Field, StrictInt

from app.schemas.event import CamelModel


class BookingRequest(CamelModel):
    # Whole tickets only (no 1.5, no "2"), and at least one. A negative count
    # would otherwise *add* seats through the conditional update.
    tickets: Annotated[StrictInt, Field(ge=1)]


class BookingResponse(CamelModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price_cents: int
    status: str
    booked_at: datetime
