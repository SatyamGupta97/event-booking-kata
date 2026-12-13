import { useCallback, useState } from 'react'
import { listEvents, searchEvents, type EventItem, type SearchFilters as Filters } from '../api/events'
import { BookModal } from '../components/BookModal'
import { EventCard } from '../components/EventCard'
import { SearchFilters } from '../components/SearchFilters'
import { FormAlert } from '../components/ui'
import { useApi } from '../api/useApi'
import { localZoneName } from '../lib/dates'

export function EventsPage() {
  const [filters, setFilters] = useState<Filters | null>(null)
  const [booking, setBooking] = useState<EventItem | null>(null)
  const request = useCallback(() => (filters ? searchEvents(filters) : listEvents()), [filters])
  const { data: events, loaded, error, reload } = useApi(request, [] as EventItem[])

  // Keep the modal on the freshest copy of its event (seats change after a booking or a 409).
  const bookingEvent = booking && (events.find((event) => event.id === booking.id) ?? booking)
  const count = events.length

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3 border-b-[1.5px] border-ink pb-4">
        <h1 className="font-display text-[64px] leading-[0.86] font-extrabold tracking-[-0.01em] uppercase sm:text-[104px]">
          <span className="block">Upcoming</span> <span className="block">events</span>
        </h1>
        <p className="font-mono text-[13px] leading-[1.7] tracking-[0.08em] uppercase sm:text-right">
          {loaded ? `${count} ${count === 1 ? 'event' : 'events'} · soonest first` : 'Loading…'}
          <br />
          Times shown in {localZoneName()}
        </p>
      </div>

      <SearchFilters onSearch={setFilters} fieldErrors={error?.fieldErrors ?? {}} />

      {error && <FormAlert>{error.message}</FormAlert>}

      {loaded && count === 0 && !error && (
        <p className="border-[1.5px] border-dashed border-ink px-5 py-8 text-center font-mono text-sm uppercase tracking-[0.08em]">
          {filters ? 'No events match these filters.' : 'No events on sale yet.'}
        </p>
      )}

      <div className="grid grid-cols-[repeat(auto-fill,minmax(min(340px,100%),1fr))] gap-6">
        {events.map((event) => (
          <EventCard key={event.id} event={event} onBook={setBooking} />
        ))}
      </div>

      {bookingEvent && (
        <BookModal event={bookingEvent} onClose={() => setBooking(null)} onSeatsChanged={reload} />
      )}
    </>
  )
}
