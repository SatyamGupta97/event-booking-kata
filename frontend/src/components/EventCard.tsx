import { useId } from 'react'
import type { EventItem } from '../api/events'
import { stubDate } from '../lib/dates'
import { bookingBlock, LOW_SEATS, seatsLeft } from '../lib/eventRules'
import { formatTicketPrice } from '../lib/money'
import { Button } from './ui'

/** Half-circle cut-outs where the stub's perforation meets the card's edge. */
function Notches({ className }: { className: string }) {
  const notch = `pointer-events-none absolute left-[95px] z-[1] h-[9px] w-[18px] border-[1.5px] border-ink bg-paper ${className}`
  return (
    <>
      <span aria-hidden="true" className={`${notch} -top-[1.5px] rounded-b-full border-t-0`} />
      <span aria-hidden="true" className={`${notch} -bottom-[1.5px] rounded-t-full border-b-0`} />
    </>
  )
}

export function Stub({ iso, faded = false }: { iso: string; faded?: boolean }) {
  const date = stubDate(iso)
  const line = faded ? 'border-muted' : 'border-ink'
  return (
    <div
      className={`flex w-[104px] flex-none flex-col items-center justify-center gap-0.5 border-r-[1.5px] border-dashed ${line} font-mono text-center uppercase`}
    >
      <span className="text-xs tracking-[0.14em]">{date.weekday}</span>
      <span className="font-display text-5xl leading-none font-extrabold">{date.day}</span>
      <span className="text-xs tracking-[0.14em]">{date.monthYear}</span>
      <time dateTime={iso} className={`mt-2.5 border-t ${line} pt-1.5 text-[13px]`}>
        {date.time}
      </time>
    </div>
  )
}

export function EventCard({ event, onBook }: { event: EventItem; onBook: (event: EventItem) => void }) {
  const titleId = useId()
  const block = bookingBlock(event)
  const started = block === 'Already started'
  const soldOut = block === 'Sold out'
  const low = event.seatsAvailable > 0 && event.seatsAvailable <= LOW_SEATS

  return (
    <article
      aria-labelledby={titleId}
      className={`relative flex min-h-[220px] border-[1.5px] ${
        started ? 'border-dashed border-muted bg-paper text-muted' : 'border-ink bg-card'
      } ${soldOut ? 'overflow-hidden' : ''}`}
    >
      {!started && <Notches className="" />}
      <Stub iso={event.startsAt} faded={started} />
      <div className="flex min-w-0 flex-1 flex-col gap-1.5 px-5 py-[18px]">
        <span className="font-mono text-[11px] tracking-[0.18em] uppercase">
          {event.category} · {event.code}
          {started && <span className="ml-1.5 border border-muted px-[5px]">Started</span>}
        </span>
        <h2 id={titleId} className="font-display text-4xl leading-[0.95] font-extrabold break-words uppercase">
          {event.name}
        </h2>
        <span className={`text-[15px] ${started ? '' : 'text-muted'}`}>{event.venue}</span>
        <div
          className={`mt-auto flex flex-wrap items-end justify-between gap-3 border-t pt-3.5 ${
            started ? 'border-dashed border-muted' : 'border-ink'
          }`}
        >
          <div className="font-mono">
            <div className="text-[22px] font-semibold">{formatTicketPrice(event.ticketPriceCents)}</div>
            {low ? (
              <div className="mt-0.5 inline-block bg-ink px-1.5 py-px text-xs tracking-[0.08em] text-paper uppercase">
                Only {event.seatsAvailable} left
              </div>
            ) : (
              <div className="text-xs tracking-[0.08em] uppercase">{seatsLeft(event.seatsAvailable)}</div>
            )}
          </div>
          {block ? (
            <Button disabled className={started ? 'px-3.5 text-[17px]' : 'px-4'}>
              {block}
            </Button>
          ) : (
            <Button onClick={() => onBook(event)}>Book</Button>
          )}
        </div>
      </div>
      {soldOut && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute top-[34%] left-[30%] -rotate-[14deg] border-4 border-double border-ink bg-card/70 px-4 py-1 font-display text-[36px] leading-none whitespace-nowrap sm:text-[46px] font-extrabold tracking-[0.12em] opacity-90"
        >
          SOLD OUT
        </div>
      )}
    </article>
  )
}
