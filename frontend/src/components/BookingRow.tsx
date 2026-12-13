import { useId, useState } from 'react'
import { cancelBooking, type MyBooking } from '../api/bookings'
import { ApiError } from '../api/client'
import { GENERIC_MESSAGE } from '../api/errors'
import type { Booking } from '../api/events'
import { dateTime, stubDate } from '../lib/dates'
import { cancelBlock, ticketCount } from '../lib/eventRules'
import { formatCents } from '../lib/money'
import { Button, Notice } from './ui'

type Props = {
  booking: MyBooking
  onCancelled: (booking: Booking) => void
  /** The server refused: reload, the booking may have changed elsewhere. */
  onRefused: () => void
}

export function BookingRow({ booking, onCancelled, onRefused }: Props) {
  const titleId = useId()
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const block = cancelBlock(booking)
  const cancelled = booking.status === 'CANCELLED'
  const date = stubDate(booking.event.startsAt)
  const line = cancelled ? 'border-muted' : 'border-ink'

  async function cancel() {
    setBusy(true)
    setError(null)
    try {
      onCancelled(await cancelBooking(booking.id))
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : GENERIC_MESSAGE)
      onRefused()
    } finally {
      setBusy(false)
      setConfirming(false)
    }
  }

  return (
    <article
      aria-labelledby={titleId}
      className={`flex flex-wrap border-[1.5px] ${cancelled ? 'border-dashed border-muted bg-paper text-muted' : 'border-ink bg-card'}`}
    >
      <div
        className={`flex w-[104px] flex-none flex-col items-center justify-center border-r-[1.5px] border-dashed ${line} py-3.5 text-center font-mono uppercase`}
      >
        <span className="font-display text-[40px] leading-none font-extrabold">{date.day}</span>
        <span className="text-xs tracking-[0.12em]">{date.monthYear}</span>
        <time dateTime={booking.event.startsAt} className="mt-1 text-xs">
          {date.time}
        </time>
      </div>

      <div className="flex min-w-0 flex-[999_1_180px] flex-col justify-center gap-1 px-4 py-4 sm:px-5">
        <h2
          id={titleId}
          className={`font-display text-[30px] leading-[0.95] font-extrabold break-words uppercase ${
            cancelled ? 'line-through decoration-2' : ''
          }`}
        >
          {booking.event.name}
        </h2>
        <span className={`text-[15px] ${cancelled ? '' : 'text-muted'}`}>
          {booking.event.venue}
          <span className="hidden sm:inline"> · </span>
          <span className="block font-mono text-xs uppercase sm:inline">Booked {dateTime(booking.bookedAt)}</span>
        </span>
      </div>

      <div
        className={`grid w-full grid-cols-[1fr_auto] items-center gap-x-3 gap-y-3 sm:gap-x-[22px] border-t-[1.5px] border-dashed ${line} px-4 py-3 font-mono sm:flex sm:w-auto sm:flex-[0_1_auto] sm:flex-wrap sm:justify-end sm:border-t-0 sm:px-5 sm:py-4`}
      >
        <span className="text-[13px] tracking-[0.06em] uppercase">{ticketCount(booking.tickets)}</span>
        <span className="text-right text-xl font-semibold">{formatCents(booking.totalPriceCents)}</span>
        <span
          className={`justify-self-start border-[1.5px] px-2 py-[3px] text-xs tracking-[0.12em] uppercase ${
            cancelled ? 'border-dashed border-muted' : 'border-ink'
          }`}
        >
          {cancelled ? 'Cancelled' : 'Confirmed'}
        </span>
        {block === 'Event started' && (
          <span className="flex min-h-11 items-center text-right text-xs tracking-[0.08em] text-muted uppercase">
            Event started · can't cancel
          </span>
        )}
        {!block && !confirming && (
          <Button variant="outline" className="px-3 text-[17px] sm:px-4" onClick={() => setConfirming(true)}>
            Cancel booking
          </Button>
        )}
      </div>

      {!block && confirming && (
        <div className="flex w-full flex-wrap items-center justify-end gap-3 border-t-[1.5px] border-dashed border-ink px-5 py-3">
          <span className="mr-auto text-[15px]">
            Cancel {ticketCount(booking.tickets)}? The seats go back on sale.
          </span>
          <Button variant="outline" className="px-4 text-[17px]" onClick={() => setConfirming(false)} disabled={busy}>
            Keep
          </Button>
          <Button variant="ink" className="px-4 text-[17px]" onClick={cancel} disabled={busy}>
            {busy ? 'Cancelling…' : 'Yes, cancel'}
          </Button>
        </div>
      )}

      {error && (
        <div className="w-full px-5 pb-4">
          <Notice>{error}</Notice>
        </div>
      )}
    </article>
  )
}
