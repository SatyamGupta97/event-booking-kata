"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_current_user, get_event_service, require_admin
from app.models.event import Event
from app.repositories.event_repository import EventSearch
from app.schemas.event import (
    AddSeatsRequest,
    EventCreate,
    EventResponse,
    EventSearchQuery,
    EventUpdate,
)
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventResponse], dependencies=[Depends(get_current_user)])
def list_events(events: EventService = Depends(get_event_service)) -> list[Event]:
    return events.list_upcoming()


@router.get(
    "/search", response_model=list[EventResponse], dependencies=[Depends(get_current_user)]
)
def search_events(
    query: Annotated[EventSearchQuery, Query()],
    events: EventService = Depends(get_event_service),
) -> list[Event]:
    return events.search(EventSearch(**query.model_dump()))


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
