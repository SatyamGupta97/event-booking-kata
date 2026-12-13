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
