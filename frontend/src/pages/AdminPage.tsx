import { useId, useState } from 'react'
import { listEvents, type EventItem } from '../api/events'
import { useApi } from '../api/useApi'
import { ActionsMenu, type EventAction } from '../components/admin/ActionsMenu'
import { AddSeatsModal } from '../components/admin/AddSeatsModal'
import { DeleteEventModal } from '../components/admin/DeleteEventModal'
import { EventFormModal } from '../components/admin/EventFormModal'
import { Button, FormAlert } from '../components/ui'
import { dateTime } from '../lib/dates'
import { seatsLeft } from '../lib/eventRules'
import { formatTicketPrice } from '../lib/money'

type Dialog = { kind: 'create' } | { kind: EventAction; event: EventItem } | null

function AdminRow({ event, onAction }: { event: EventItem; onAction: (action: EventAction) => void }) {
  const titleId = useId()
  return (
    <article aria-labelledby={titleId} className="flex flex-wrap items-center border-[1.5px] border-ink bg-card">
      <div className="flex min-w-0 flex-[999_1_240px] flex-col gap-1 px-4 py-4 sm:px-5">
        <span className="font-mono text-[11px] tracking-[0.18em] uppercase">
          {event.category} · {event.code}
        </span>
        <h2 id={titleId} className="font-display text-[30px] leading-[0.95] font-extrabold break-words uppercase">
          {event.name}
        </h2>
        <span className="text-[15px] text-muted">
          {event.venue}
          <span className="hidden sm:inline"> · </span>
          <span className="block font-mono text-xs uppercase sm:inline">{dateTime(event.startsAt)}</span>
        </span>
      </div>
      <div className="flex w-full items-center justify-between gap-x-[22px] border-t-[1.5px] border-dashed border-ink px-4 py-3 font-mono sm:w-auto sm:flex-[0_1_auto] sm:border-t-0 sm:px-5 sm:py-4">
        <span className="text-xl font-semibold">{formatTicketPrice(event.ticketPriceCents)}</span>
        <span className="text-xs tracking-[0.08em] whitespace-nowrap uppercase">{seatsLeft(event.seatsAvailable)}</span>
        <ActionsMenu eventName={event.name} onSelect={onAction} />
      </div>
    </article>
  )
}

export function AdminPage() {
  const { data: events, loaded, error, reload } = useApi(listEvents, [] as EventItem[])
  const [dialog, setDialog] = useState<Dialog>(null)

  const close = () => setDialog(null)
  const saved = () => {
    setDialog(null)
    reload()
  }

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4 border-b-[1.5px] border-ink pb-3.5">
        <div className="flex flex-col gap-2">
          <h1 className="font-display text-[56px] leading-[0.86] font-extrabold uppercase sm:text-[84px]">
            Manage events
          </h1>
          <p className="font-mono text-[13px] tracking-[0.08em] uppercase">
            {loaded ? `${events.length} upcoming · soonest first` : 'Loading…'}
          </p>
        </div>
        <Button onClick={() => setDialog({ kind: 'create' })}>New event</Button>
      </div>

      {error && <FormAlert>{error.message}</FormAlert>}

      {loaded && events.length === 0 && !error && (
        <p className="border-[1.5px] border-dashed border-ink px-5 py-8 text-center font-mono text-sm tracking-[0.08em] uppercase">
          No upcoming events. Create one to put it on sale.
        </p>
      )}

      <div className="flex flex-col gap-4">
        {events.map((event) => (
          <AdminRow key={event.id} event={event} onAction={(kind) => setDialog({ kind, event })} />
        ))}
      </div>

      {dialog?.kind === 'create' && <EventFormModal onClose={close} onSaved={saved} />}
      {dialog?.kind === 'edit' && <EventFormModal event={dialog.event} onClose={close} onSaved={saved} />}
      {dialog?.kind === 'seats' && <AddSeatsModal event={dialog.event} onClose={close} onSaved={saved} />}
      {dialog?.kind === 'delete' && <DeleteEventModal event={dialog.event} onClose={close} onDeleted={saved} />}
    </>
  )
}
