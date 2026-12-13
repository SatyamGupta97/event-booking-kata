"""Request/response shapes for events. JSON uses camelCase; Python stays snake_case."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class EventCreate(CamelModel):
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price_cents: int
    seats_available: int


class EventResponse(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
