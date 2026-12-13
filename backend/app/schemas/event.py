"""Request/response shapes for events. JSON uses camelCase; Python stays snake_case."""
from datetime import UTC, datetime
from typing import Annotated

from pydantic import AwareDatetime, ConfigDict, Field, StringConstraints, field_validator
from pydantic import model_validator

from app.domain.categories import Category
from app.schemas.common import CamelModel, NonNegativeInt, PositiveInt


class EventDetails(CamelModel):
    """The editable fields and their rules, shared by create and update."""

    # " rock-01" and "ROCK-01" are the same code, so the uniqueness check can't
    # be dodged with case or spaces.
    code: Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1)]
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
    seats: PositiveInt


class EventSearchQuery(CamelModel):
    """Search filters from the query string; every one is optional."""

    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    starts_from: AwareDatetime | None = Field(None, alias="from")
    starts_to: AwareDatetime | None = Field(None, alias="to")
    # Plain int, not StrictInt: query-string values always arrive as text.
    min_price_cents: int | None = Field(None, ge=0)
    max_price_cents: int | None = Field(None, ge=0)

    @model_validator(mode="after")
    def ranges_are_in_order(self) -> "EventSearchQuery":
        if self.starts_from and self.starts_to and self.starts_from > self.starts_to:
            raise ValueError("'from' must not be after 'to'")
        if (
            self.min_price_cents is not None
            and self.max_price_cents is not None
            and self.min_price_cents > self.max_price_cents
        ):
            raise ValueError("'minPriceCents' must not be above 'maxPriceCents'")
        return self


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
