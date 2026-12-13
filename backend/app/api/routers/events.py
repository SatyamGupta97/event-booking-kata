"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user, get_event_service, require_admin
from app.models.event import Event
from app.schemas.event import EventCreate, EventResponse
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventResponse], dependencies=[Depends(get_current_user)])
def list_events(events: EventService = Depends(get_event_service)) -> list[Event]:
    return events.list_upcoming()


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
