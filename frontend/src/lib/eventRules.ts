import type { MyBooking } from '../api/bookings'
import type { EventItem } from '../api/events'

export const LOW_SEATS = 5

/** Why an event can't be booked right now, or null if it can. Mirrors the API's 409s. */
export function bookingBlock(event: EventItem, now: number = Date.now()): 'Sold out' | 'Already started' | null {
  if (Date.parse(event.startsAt) <= now) return 'Already started'
  if (event.seatsAvailable === 0) return 'Sold out'
  return null
}

export function seatsLeft(seats: number): string {
  return `${seats} ${seats === 1 ? 'seat' : 'seats'} left`
}

/** Why a booking can't be cancelled, or null if it can. Mirrors the API's 409s. */
export function cancelBlock(booking: MyBooking, now: number = Date.now()): 'Cancelled' | 'Event started' | null {
  if (booking.status === 'CANCELLED') return 'Cancelled'
  if (Date.parse(booking.event.startsAt) <= now) return 'Event started'
  return null
}

export function ticketCount(tickets: number): string {
  return `${tickets} ${tickets === 1 ? 'ticket' : 'tickets'}`
}
