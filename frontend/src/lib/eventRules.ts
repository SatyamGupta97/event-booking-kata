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
