import { useId, useState } from 'react'
import { ApiError } from '../../api/client'
import { GENERIC_MESSAGE } from '../../api/errors'
import { deleteEvent, type EventItem } from '../../api/events'
import { Modal } from '../Modal'
import { Button, Notice } from '../ui'
import { DialogHeading } from './DialogHeading'

type Props = { event: EventItem; onClose: () => void; onDeleted: () => void }

export function DeleteEventModal({ event, onClose, onDeleted }: Props) {
  const titleId = useId()
  const [busy, setBusy] = useState(false)
  const [refusal, setRefusal] = useState<{ message: string; hasBookings: boolean } | null>(null)

  async function confirm() {
    setBusy(true)
    try {
      await deleteEvent(event.id)
      onDeleted()
    } catch (error) {
      const api = error instanceof ApiError ? error : null
      setRefusal({ message: api?.message ?? GENERIC_MESSAGE, hasBookings: api?.status === 409 })
      setBusy(false)
    }
  }

  return (
    <Modal labelledBy={titleId} onClose={onClose}>
      <div className="flex flex-col gap-[18px]">
        <DialogHeading id={titleId} eyebrow={`${event.code} · ${event.venue}`} title={`Delete ${event.name}?`} />
        <div aria-hidden="true" className="border-t-[1.5px] border-dashed border-ink" />

        {refusal ? (
          <Notice>
            <strong className="font-semibold">{refusal.message}.</strong>
            {refusal.hasBookings && ' Any booking keeps the event, even a cancelled one, so the booking history stays intact.'}
          </Notice>
        ) : (
          <p className="text-[15px] leading-snug">
            This removes the event for good. Events that have bookings can't be deleted.
          </p>
        )}

        <div className="flex flex-wrap justify-end gap-3 border-t-4 border-double border-ink pt-4">
          {refusal ? (
            <Button variant="outline" onClick={onClose}>
              Close
            </Button>
          ) : (
            <>
              <Button variant="outline" onClick={onClose} disabled={busy}>
                Keep event
              </Button>
              <Button variant="ink" onClick={confirm} disabled={busy}>
                {busy ? 'Deleting…' : 'Delete event'}
              </Button>
            </>
          )}
        </div>
      </div>
    </Modal>
  )
}
