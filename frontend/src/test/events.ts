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
