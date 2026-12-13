"""Booking endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends, status

from app.api.dependencies import CurrentUser, get_booking_service, get_current_user
from app.models.booking import Booking
from app.schemas.booking import BookingRequest, BookingResponse, MyBookingResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post(
    "/events/{event_id}/book",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingResponse,
)
def book_tickets(
    event_id: int,
    payload: BookingRequest,
    user: CurrentUser = Depends(get_current_user),
    bookings: BookingService = Depends(get_booking_service),
) -> Booking:
    return bookings.book(user.id, event_id, payload.tickets)


@router.get("/bookings/me", response_model=list[MyBookingResponse])
def my_bookings(
    user: CurrentUser = Depends(get_current_user),
    bookings: BookingService = Depends(get_booking_service),
) -> list[Booking]:
    return bookings.list_mine(user.id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    user: CurrentUser = Depends(get_current_user),
    bookings: BookingService = Depends(get_booking_service),
) -> Booking:
    return bookings.cancel(user.id, booking_id)
