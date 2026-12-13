"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends, Query, status
from pydantic import AwareDatetime

from app.api.dependencies import get_current_user, get_event_service, require_admin
from app.domain.categories import Category
from app.models.event import Event
from app.repositories.event_repository import EventSearch
from app.schemas.event import AddSeatsRequest, EventCreate, EventResponse, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventResponse], dependencies=[Depends(get_current_user)])
def list_events(events: EventService = Depends(get_event_service)) -> list[Event]:
    return events.list_upcoming()


@router.get(
    "/search", response_model=list[EventResponse], dependencies=[Depends(get_current_user)]
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: Category | None = None,
    starts_from: AwareDatetime | None = Query(None, alias="from"),
    starts_to: AwareDatetime | None = Query(None, alias="to"),
    min_price_cents: int | None = Query(None, alias="minPriceCents", ge=0),
    max_price_cents: int | None = Query(None, alias="maxPriceCents", ge=0),
    events: EventService = Depends(get_event_service),
) -> list[Event]:
    return events.search(
        EventSearch(
            name=name,
            venue=venue,
            category=category,
            starts_from=starts_from,
            starts_to=starts_to,
            min_price_cents=min_price_cents,
            max_price_cents=max_price_cents,
        )
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def create_event(
    payload: EventCreate, events: EventService = Depends(get_event_service)
) -> Event:
    return events.create(Event(**payload.model_dump()))


@router.put(
    "/{event_id}", response_model=EventResponse, dependencies=[Depends(require_admin)]
)
def update_event(
    event_id: int, payload: EventUpdate, events: EventService = Depends(get_event_service)
) -> Event:
    return events.update(event_id, payload.model_dump())


@router.delete(
    "/{event_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_admin)]
)
def delete_event(event_id: int, events: EventService = Depends(get_event_service)) -> None:
    events.delete(event_id)


@router.post(
    "/{event_id}/add-seats", response_model=EventResponse, dependencies=[Depends(require_admin)]
)
def add_seats(
    event_id: int, payload: AddSeatsRequest, events: EventService = Depends(get_event_service)
) -> Event:
    return events.add_seats(event_id, payload.seats)
