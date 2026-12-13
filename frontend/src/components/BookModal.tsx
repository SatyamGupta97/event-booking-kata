import { useId, useState } from 'react'
import { Link } from 'react-router'
import { ApiError } from '../api/client'
import { GENERIC_MESSAGE } from '../api/errors'
import { bookEvent, type Booking, type EventItem } from '../api/events'
import { localZoneName, oneLineDate } from '../lib/dates'
import { bookingBlock, seatsLeft } from '../lib/eventRules'
import { formatCents } from '../lib/money'
import { Modal } from './Modal'
import { Button, Notice } from './ui'

type Props = {
  /** The live event from the list, so a refresh after a 409 updates the seats shown here. */
  event: EventItem
  onClose: () => void
  /** Seats changed on the server (booked, or someone else did): reload the list. */
  onSeatsChanged: () => void
}

const stepButton =
  'size-12 cursor-pointer font-mono text-[22px] disabled:cursor-not-allowed disabled:text-muted/50'

export function BookModal({ event, onClose, onSeatsChanged }: Props) {
  const titleId = useId()
  const [chosen, setChosen] = useState(1)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [booking, setBooking] = useState<Booking | null>(null)

  const max = event.seatsAvailable
  // Clamped on every render, so a refresh that lowers the seats lowers the count too.
  const tickets = Math.max(1, Math.min(chosen, max))
  const block = bookingBlock(event)

  async function confirm() {
    setBusy(true)
    setError(null)
    try {
      setBooking(await bookEvent(event.id, tickets))
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : GENERIC_MESSAGE)
    } finally {
      setBusy(false)
      onSeatsChanged()
    }
  }

  return (
    <Modal labelledBy={titleId} onClose={onClose}>
      <div className="flex flex-col gap-[18px]">
        <div className="flex flex-col gap-1.5 pr-10">
          <span className="font-mono text-[11px] tracking-[0.18em] uppercase">Book tickets · {event.category}</span>
          <h2 id={titleId} className="font-display text-[52px] leading-[0.9] font-extrabold break-words uppercase">
            {event.name}
          </h2>
          <span className="font-mono text-[13px] tracking-[0.04em] uppercase">
            {oneLineDate(event.startsAt)} {localZoneName()} · {event.venue}
          </span>
        </div>

        <div aria-hidden="true" className="border-t-[1.5px] border-dashed border-ink" />

        {booking ? (
          <>
            <div className="flex items-center justify-between gap-4">
              <p className="-rotate-6 border-4 border-double border-ink px-3 py-0.5 font-display text-4xl font-extrabold tracking-[0.12em] uppercase">
                Booked
              </p>
              <div className="text-right font-mono">
                <div className="text-sm">
                  {booking.tickets} × {formatCents(event.ticketPriceCents)}
                </div>
                <div className="text-[30px] font-semibold">{formatCents(booking.totalPriceCents)}</div>
              </div>
            </div>
            <div className="flex flex-wrap items-center justify-end gap-3 border-t-4 border-double border-ink pt-4">
              <Link to="/bookings" className="font-mono text-[13px] underline underline-offset-4">
                View my bookings
              </Link>
              <Button variant="outline" onClick={onClose}>
                Done
              </Button>
            </div>
          </>
        ) : (
          <>
            <div className="flex items-center justify-between gap-4">
              <div className="flex flex-col gap-1">
                <span id={`${titleId}-qty`} className="font-mono text-[11px] tracking-[0.18em] uppercase">
                  Tickets
                </span>
                <span className="font-mono text-xs text-muted">{seatsLeft(max)}</span>
              </div>
              <div role="group" aria-labelledby={`${titleId}-qty`} className="flex border-[1.5px] border-ink">
                <button
                  type="button"
                  aria-label="One ticket fewer"
                  className={`${stepButton} border-r-[1.5px] border-ink`}
                  disabled={tickets <= 1 || busy}
                  onClick={() => setChosen(tickets - 1)}
                >
                  −
                </button>
                <output
                  role="status"
                  aria-live="polite"
                  className="flex w-16 items-center justify-center font-mono text-2xl font-semibold"
                >
                  {tickets}
                </output>
                <button
                  type="button"
                  aria-label="One ticket more"
                  className={`${stepButton} border-l-[1.5px] border-ink`}
                  disabled={tickets >= max || busy}
                  onClick={() => setChosen(tickets + 1)}
                >
                  +
                </button>
              </div>
            </div>

            <div className="flex items-baseline justify-between gap-3 border-t border-b-4 border-ink border-b-double py-3.5 font-mono">
              <span className="text-sm">
                {tickets} × {formatCents(event.ticketPriceCents)}
              </span>
              <span className="text-[30px] font-semibold">{formatCents(tickets * event.ticketPriceCents)}</span>
            </div>

            {error && <Notice>{error}</Notice>}

            <div className="flex flex-wrap items-center justify-end gap-3">
              <Button variant="outline" onClick={onClose}>
                Back
              </Button>
              {block ? (
                <Button disabled>{block}</Button>
              ) : (
                <Button onClick={confirm} disabled={busy} className="px-6 text-xl">
                  {busy ? 'Booking…' : 'Confirm booking'}
                </Button>
              )}
            </div>
          </>
        )}
      </div>
    </Modal>
  )
}
