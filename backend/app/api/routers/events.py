"""Event endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", dependencies=[Depends(HTTPBearer())])
def list_events() -> list:
    return []
