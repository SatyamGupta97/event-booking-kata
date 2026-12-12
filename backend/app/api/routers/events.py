"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", dependencies=[Depends(get_current_user)])
def list_events() -> list:
    return []


@router.post("", dependencies=[Depends(require_admin)])
def create_event() -> None:
    # Placeholder: creating events arrives with the "admin creates an event" test.
    return None
