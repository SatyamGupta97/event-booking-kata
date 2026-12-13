import { useId } from 'react'
import { addSeats, type EventItem } from '../../api/events'
import { seatsLeft } from '../../lib/eventRules'
import { Modal } from '../Modal'
import { Button, FormAlert, TextField } from '../ui'
import { useFormSubmit } from '../useFormSubmit'
import { DialogHeading } from './DialogHeading'

type Props = { event: EventItem; onClose: () => void; onSaved: () => void }

export function AddSeatsModal({ event, onClose, onSaved }: Props) {
  const titleId = useId()
  const { busy, message, fieldErrors, onSubmit } = useFormSubmit(async (form) => {
    const value = String(form.get('seats') ?? '').trim()
    await addSeats(event.id, value === '' ? undefined : Number(value))
    onSaved()
  })

  return (
    <Modal labelledBy={titleId} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-[18px]">
        <DialogHeading id={titleId} eyebrow={event.name} title="Add seats" />
        <div aria-hidden="true" className="border-t-[1.5px] border-dashed border-ink" />
        {message && <FormAlert>{message}</FormAlert>}
        <TextField
          label="Seats to add"
          name="seats"
          type="number"
          min="1"
          step="1"
          inputMode="numeric"
          hint={`${seatsLeft(event.seatsAvailable)} now`}
          error={fieldErrors.seats}
        />
        <div className="flex flex-wrap justify-end gap-3 border-t-4 border-double border-ink pt-4">
          <Button variant="outline" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button type="submit" disabled={busy}>
            {busy ? 'Adding…' : 'Add seats'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}
