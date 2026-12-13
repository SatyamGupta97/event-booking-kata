export type Category = 'concert' | 'conference' | 'sports' | 'theatre'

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
