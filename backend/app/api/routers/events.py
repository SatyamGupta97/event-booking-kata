"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", dependencies=[Depends(get_current_user)])
def list_events() -> list:
    return []
