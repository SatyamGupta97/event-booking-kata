"""Request/response shapes for events. JSON uses camelCase; Python stays snake_case."""
from datetime import UTC, datetime
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt, field_validator
from pydantic.alias_generators import to_camel

from app.domain.categories import Category

# Whole numbers only (no 25.5, no "2500"), and never negative: 0 means a free
# event or no seats yet.
NonNegativeInt = Annotated[StrictInt, Field(ge=0)]


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class EventDetails(CamelModel):
    """The editable fields and their rules, shared by create and update."""

    code: str
    name: str
    venue: str
    category: Category
    # A timezone is required, so "has this event started?" is never ambiguous.
    starts_at: AwareDatetime
    ticket_price_cents: NonNegativeInt

    @field_validator("starts_at")
    @classmethod
    def starts_in_the_future(cls, starts_at: datetime) -> datetime:
        if starts_at <= datetime.now(UTC):
            raise ValueError("Event must start in the future")
        return starts_at


class EventCreate(EventDetails):
    seats_available: NonNegativeInt


class EventUpdate(EventDetails):
    # A full replacement of the editable fields. Anything else, seatsAvailable
    # included, is a 422: seats change only through bookings and add-seats.
    model_config = ConfigDict(extra="forbid")


class AddSeatsRequest(CamelModel):
    seats: Annotated[StrictInt, Field(ge=1)]


class EventResponse(CamelModel):
    # Its own field list, not a subclass of EventCreate: the input rules (such as
    # "starts in the future") must not run on events read back from the database.
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price_cents: int
    seats_available: int
