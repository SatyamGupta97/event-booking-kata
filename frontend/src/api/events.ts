import { apiRequest } from './client'

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre'] as const
export type Category = (typeof CATEGORIES)[number]

export type EventItem = {
  id: number
  code: string
  name: string
  venue: string
  category: Category
  startsAt: string
  ticketPriceCents: number
  seatsAvailable: number
}

/** Query parameters of GET /api/events/search; leave a filter out to not filter on it. */
export type SearchFilters = Partial<{
  name: string
  venue: string
  category: Category
  from: string
  to: string
  minPriceCents: number
  maxPriceCents: number
}>

export type Booking = {
  id: number
  eventId: number
  tickets: number
  totalPriceCents: number
  status: 'CONFIRMED' | 'CANCELLED'
  bookedAt: string
}

export function listEvents() {
  return apiRequest<EventItem[]>('/api/events')
}

export function searchEvents(filters: SearchFilters) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined) params.set(key, String(value))
  }
  return apiRequest<EventItem[]>(`/api/events/search?${params}`)
}

export function bookEvent(eventId: number, tickets: number) {
  return apiRequest<Booking>(`/api/events/${eventId}/book`, { method: 'POST', body: { tickets } })
}

/** The editable fields, as sent by the admin form. Left undefined, the API reports them missing. */
export type EventDetails = Partial<Omit<EventItem, 'id' | 'seatsAvailable'>>

export function createEvent(details: EventDetails & { seatsAvailable?: number }) {
  return apiRequest<EventItem>('/api/events', { method: 'POST', body: details })
}

export function updateEvent(eventId: number, details: EventDetails) {
  return apiRequest<EventItem>(`/api/events/${eventId}`, { method: 'PUT', body: details })
}

export function deleteEvent(eventId: number) {
  return apiRequest<void>(`/api/events/${eventId}`, { method: 'DELETE' })
}

export function addSeats(eventId: number, seats: number | undefined) {
  return apiRequest<EventItem>(`/api/events/${eventId}/add-seats`, { method: 'POST', body: { seats } })
}
