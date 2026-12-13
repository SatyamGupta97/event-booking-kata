import { useId } from 'react'
import { ApiError } from '../../api/client'
import { CATEGORIES, createEvent, updateEvent, type Category, type EventDetails, type EventItem } from '../../api/events'
import { fromLocalInput, localZoneName, toLocalInput } from '../../lib/dates'
import { Modal } from '../Modal'
import { Button, FormAlert, SelectField, TextField } from '../ui'
import { useFormSubmit } from '../useFormSubmit'
import { DialogHeading } from './DialogHeading'

function text(form: FormData, key: string): string | undefined {
  const value = String(form.get(key) ?? '').trim()
  return value === '' ? undefined : value
}

function number(form: FormData, key: string): number | undefined {
  const value = text(form, key)
  return value === undefined ? undefined : Number(value)
}

function readDetails(form: FormData): EventDetails {
  const startsAt = text(form, 'startsAt')
  const rupees = number(form, 'ticketPrice')
  return {
    code: text(form, 'code'),
    name: text(form, 'name'),
    venue: text(form, 'venue'),
    category: text(form, 'category') as Category | undefined,
    startsAt: startsAt && fromLocalInput(startsAt),
    ticketPriceCents: rupees === undefined ? undefined : Math.round(rupees * 100),
  }
}

type Props = {
  /** The event to edit; leave out to create one. */
  event?: EventItem
  onClose: () => void
  onSaved: () => void
}

export function EventFormModal({ event, onClose, onSaved }: Props) {
  const titleId = useId()
  const editing = event !== undefined

  const { busy, message, fieldErrors, onSubmit } = useFormSubmit(async (form) => {
    const details = readDetails(form)
    try {
      if (editing) await updateEvent(event.id, details)
      else await createEvent({ ...details, seatsAvailable: number(form, 'seatsAvailable') })
    } catch (error) {
      // The only 409 here is a duplicate code: put it on the field the admin has to change.
      if (error instanceof ApiError && error.status === 409) {
        throw new ApiError(409, error.message, { code: error.message })
      }
      throw error
    }
    onSaved()
  })

  return (
    <Modal labelledBy={titleId} onClose={onClose} wide>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-[18px]">
        <DialogHeading id={titleId} eyebrow={editing ? event.name : 'Admin'} title={editing ? 'Edit event' : 'New event'} />
        <div aria-hidden="true" className="border-t-[1.5px] border-dashed border-ink" />

        {message && <FormAlert>{message}</FormAlert>}

        <div className="grid gap-4 sm:grid-cols-2">
          <TextField
            label="Code"
            name="code"
            defaultValue={event?.code}
            autoCapitalize="characters"
            hint="Unique, saved in capitals"
            error={fieldErrors.code}
          />
          <SelectField label="Category" name="category" defaultValue={event?.category ?? ''} error={fieldErrors.category}>
            <option value="" disabled>
              Choose…
            </option>
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </SelectField>
          <TextField label="Name" name="name" defaultValue={event?.name} error={fieldErrors.name} className="sm:col-span-2" />
          <TextField
            label="Venue"
            name="venue"
            defaultValue={event?.venue}
            error={fieldErrors.venue}
            className="sm:col-span-2"
          />
          <TextField
            label="Starts at"
            name="startsAt"
            type="datetime-local"
            defaultValue={event && toLocalInput(event.startsAt)}
            hint={`Your time zone, ${localZoneName()}`}
            error={fieldErrors.startsAt}
          />
          <TextField
            label="Ticket price (₹)"
            name="ticketPrice"
            type="number"
            min="0"
            step="0.01"
            inputMode="decimal"
            defaultValue={event && String(event.ticketPriceCents / 100)}
            hint="0 for a free event"
            error={fieldErrors.ticketPriceCents}
          />
          {!editing && (
            <TextField
              label="Seats"
              name="seatsAvailable"
              type="number"
              min="0"
              step="1"
              inputMode="numeric"
              hint="Can be 0, add seats later"
              error={fieldErrors.seatsAvailable}
            />
          )}
        </div>

        <div className="flex flex-wrap justify-end gap-3 border-t-4 border-double border-ink pt-4">
          <Button variant="outline" onClick={onClose} disabled={busy}>
            Cancel
          </Button>
          <Button type="submit" disabled={busy}>
            {busy ? 'Saving…' : editing ? 'Save changes' : 'Create event'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}
