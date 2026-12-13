import { apiRequest } from './client'
import type { Booking, Category } from './events'

export type BookedEvent = {
  id: number
  code: string
  name: string
  venue: string
  category: Category
  startsAt: string
}

export type MyBooking = Booking & { event: BookedEvent }

export function myBookings() {
  return apiRequest<MyBooking[]>('/api/bookings/me')
}

export function cancelBooking(bookingId: number) {
  return apiRequest<Booking>(`/api/bookings/${bookingId}/cancel`, { method: 'POST' })
}
