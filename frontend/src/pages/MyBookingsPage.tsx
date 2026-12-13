import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { myBookings, type MyBooking } from '../api/bookings'
import { ApiError } from '../api/client'
import { GENERIC_MESSAGE } from '../api/errors'
import type { Booking } from '../api/events'
import { BookingRow } from '../components/BookingRow'
import { FormAlert } from '../components/ui'

type Load = { bookings: MyBooking[]; loaded: boolean; message: string | null }

export function MyBookingsPage() {
  const [version, setVersion] = useState(0)
  const [load, setLoad] = useState<Load>({ bookings: [], loaded: false, message: null })

  useEffect(() => {
    let current = true
    myBookings().then(
      (bookings) => current && setLoad({ bookings, loaded: true, message: null }),
      (error: unknown) =>
        current &&
        setLoad((previous) => ({
          ...previous,
          loaded: true,
          message: error instanceof ApiError ? error.message : GENERIC_MESSAGE,
        })),
    )
    return () => {
      current = false
    }
  }, [version])

  function markCancelled(updated: Booking) {
    setLoad((previous) => ({
      ...previous,
      bookings: previous.bookings.map((booking) =>
        booking.id === updated.id ? { ...booking, status: updated.status } : booking,
      ),
    }))
  }

  const count = load.bookings.length

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3 border-b-[1.5px] border-ink pb-3.5">
        <h1 className="font-display text-[56px] leading-[0.86] font-extrabold uppercase sm:text-[84px]">My bookings</h1>
        <p className="font-mono text-[13px] tracking-[0.08em] uppercase">
          {load.loaded ? `${count} ${count === 1 ? 'booking' : 'bookings'} · newest first` : 'Loading…'}
        </p>
      </div>

      {load.message && <FormAlert>{load.message}</FormAlert>}

      {load.loaded && count === 0 && !load.message && (
        <div className="flex flex-col items-center gap-3 border-[1.5px] border-dashed border-ink px-5 py-8 text-center">
          <p className="font-mono text-sm tracking-[0.08em] uppercase">No bookings yet.</p>
          <Link to="/events" className="font-mono text-[13px] underline underline-offset-4">
            Browse events
          </Link>
        </div>
      )}

      <div className="flex flex-col gap-5">
        {load.bookings.map((booking) => (
          <BookingRow
            key={booking.id}
            booking={booking}
            onCancelled={markCancelled}
            onRefused={() => setVersion((value) => value + 1)}
          />
        ))}
      </div>
    </>
  )
}
