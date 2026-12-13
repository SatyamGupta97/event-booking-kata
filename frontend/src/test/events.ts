import type { BookedEvent, MyBooking } from '../api/bookings'
import type { EventItem } from '../api/events'

export function anEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 1,
    code: 'ROCK-01',
    name: 'Rock Night',
    venue: 'Main Hall',
    category: 'concert',
    startsAt: '2030-03-01T19:00:00Z',
    ticketPriceCents: 2500,
    seatsAvailable: 98,
    ...overrides,
  }
}

export function aBooking(overrides: Partial<MyBooking> = {}, event: Partial<BookedEvent> = {}): MyBooking {
  return {
    id: 9,
    eventId: 1,
    tickets: 2,
    totalPriceCents: 5000,
    status: 'CONFIRMED',
    bookedAt: '2026-12-13T10:00:00Z',
    event: {
      id: 1,
      code: 'ROCK-01',
      name: 'Rock Night',
      venue: 'Main Hall',
      category: 'concert',
      startsAt: '2030-03-01T19:00:00Z',
      ...event,
    },
    ...overrides,
  }
}
