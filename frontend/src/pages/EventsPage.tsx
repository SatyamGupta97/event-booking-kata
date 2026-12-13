import { useEffect, useState } from 'react'
import { ApiError } from '../api/client'
import { GENERIC_MESSAGE } from '../api/errors'
import { listEvents, searchEvents, type EventItem, type SearchFilters as Filters } from '../api/events'
import { BookModal } from '../components/BookModal'
import { EventCard } from '../components/EventCard'
import { SearchFilters } from '../components/SearchFilters'
import { FormAlert } from '../components/ui'
import { localZoneName } from '../lib/dates'

type Load = { events: EventItem[]; loaded: boolean; message: string | null; fieldErrors: Record<string, string> }

export function EventsPage() {
  const [filters, setFilters] = useState<Filters | null>(null)
  const [version, setVersion] = useState(0)
  const [load, setLoad] = useState<Load>({ events: [], loaded: false, message: null, fieldErrors: {} })
  const [booking, setBooking] = useState<EventItem | null>(null)

  useEffect(() => {
    let current = true
    ;(filters ? searchEvents(filters) : listEvents()).then(
      (events) => current && setLoad({ events, loaded: true, message: null, fieldErrors: {} }),
      (error: unknown) => {
        if (!current) return
        const api = error instanceof ApiError ? error : null
        setLoad((previous) => ({
          ...previous,
          loaded: true,
          message: api?.message ?? GENERIC_MESSAGE,
          fieldErrors: api?.fieldErrors ?? {},
        }))
      },
    )
    return () => {
      current = false
    }
  }, [filters, version])

  const reload = () => setVersion((value) => value + 1)
  // Keep the modal on the freshest copy of its event (seats change after a booking or a 409).
  const bookingEvent = booking && (load.events.find((event) => event.id === booking.id) ?? booking)
  const count = load.events.length

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3 border-b-[1.5px] border-ink pb-4">
        <h1 className="font-display text-[64px] leading-[0.86] font-extrabold tracking-[-0.01em] uppercase sm:text-[104px]">
          <span className="block">Upcoming</span> <span className="block">events</span>
        </h1>
        <p className="font-mono text-[13px] leading-[1.7] tracking-[0.08em] uppercase sm:text-right">
          {load.loaded ? `${count} ${count === 1 ? 'event' : 'events'} · soonest first` : 'Loading…'}
          <br />
          Times shown in {localZoneName()}
        </p>
      </div>

      <SearchFilters onSearch={setFilters} fieldErrors={load.fieldErrors} />

      {load.message && <FormAlert>{load.message}</FormAlert>}

      {load.loaded && count === 0 && !load.message && (
        <p className="border-[1.5px] border-dashed border-ink px-5 py-8 text-center font-mono text-sm uppercase tracking-[0.08em]">
          {filters ? 'No events match these filters.' : 'No events on sale yet.'}
        </p>
      )}

      <div className="grid grid-cols-[repeat(auto-fill,minmax(min(340px,100%),1fr))] gap-6">
        {load.events.map((event) => (
          <EventCard key={event.id} event={event} onBook={setBooking} />
        ))}
      </div>

      {bookingEvent && (
        <BookModal event={bookingEvent} onClose={() => setBooking(null)} onSeatsChanged={reload} />
      )}
    </>
  )
}
