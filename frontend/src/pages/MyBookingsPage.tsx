import { Link } from 'react-router'
import { myBookings, type MyBooking } from '../api/bookings'
import type { Booking } from '../api/events'
import { useApi } from '../api/useApi'
import { BookingRow } from '../components/BookingRow'
import { FormAlert } from '../components/ui'

export function MyBookingsPage() {
  const { data: bookings, loaded, error, reload, update } = useApi(myBookings, [] as MyBooking[])

  function markCancelled(updated: Booking) {
    update((current) =>
      current.map((booking) => (booking.id === updated.id ? { ...booking, status: updated.status } : booking)),
    )
  }

  const count = bookings.length

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3 border-b-[1.5px] border-ink pb-3.5">
        <h1 className="font-display text-[56px] leading-[0.86] font-extrabold uppercase sm:text-[84px]">My bookings</h1>
        <p className="font-mono text-[13px] tracking-[0.08em] uppercase">
          {loaded ? `${count} ${count === 1 ? 'booking' : 'bookings'} · newest first` : 'Loading…'}
        </p>
      </div>

      {error && <FormAlert>{error.message}</FormAlert>}

      {loaded && count === 0 && !error && (
        <div className="flex flex-col items-center gap-3 border-[1.5px] border-dashed border-ink px-5 py-8 text-center">
          <p className="font-mono text-sm tracking-[0.08em] uppercase">No bookings yet.</p>
          <Link to="/events" className="font-mono text-[13px] underline underline-offset-4">
            Browse events
          </Link>
        </div>
      )}

      <div className="flex flex-col gap-5">
        {bookings.map((booking) => (
          <BookingRow
            key={booking.id}
            booking={booking}
            onCancelled={markCancelled}
            onRefused={reload}
          />
        ))}
      </div>
    </>
  )
}
