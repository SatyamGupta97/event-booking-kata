import { fireEvent, screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { tokenStore } from '../api/token'
import { anEvent } from '../test/events'
import { fakeToken } from '../test/fakeToken'
import { callsTo, jsonResponse, mockFetch, serve } from '../test/http'
import { renderApp } from '../test/renderApp'

let fetchMock: ReturnType<typeof mockFetch>

beforeEach(() => {
  fetchMock = mockFetch()
  tokenStore.set(fakeToken({ role: 'ADMIN' }))
})

function row(name: string) {
  return screen.findByRole('article', { name })
}

async function openAction(user: ReturnType<typeof renderApp>['user'], eventName: string, action: string) {
  await user.click(within(await row(eventName)).getByRole('button', { name: `Actions for ${eventName}` }))
  await user.click(screen.getByRole('button', { name: action }))
}

/** datetime-local is filled through a change event; typing into it is not reliable in jsdom. */
function setStartsAt(dialog: HTMLElement, value: string) {
  fireEvent.change(within(dialog).getByLabelText('Starts at'), { target: { value } })
}

describe('admin access', () => {
  it('sends a regular user back to events', async () => {
    tokenStore.set(fakeToken({ role: 'USER' }))
    renderApp('/admin')

    expect(await screen.findByRole('heading', { name: /upcoming events/i })).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Admin' })).not.toBeInTheDocument()
  })
})

describe('create event', () => {
  it('sends the form with the start time as ISO with the local offset, rupees as paise', async () => {
    let events = [anEvent()]
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, events),
      'POST /api/events': ({ body }) => {
        const created = { ...anEvent({ id: 2 }), ...(body as object) }
        events = [...events, created]
        return jsonResponse(201, created)
      },
    })
    const { user } = renderApp('/admin')

    await user.click(await screen.findByRole('button', { name: 'New event' }))
    const dialog = screen.getByRole('dialog', { name: 'New event' })
    await user.type(within(dialog).getByLabelText('Code'), 'JAZZ-01')
    await user.type(within(dialog).getByLabelText('Name'), 'Jazz Evening')
    await user.type(within(dialog).getByLabelText('Venue'), 'Riverside Hall')
    await user.selectOptions(within(dialog).getByLabelText('Category'), 'concert')
    setStartsAt(dialog, '2030-04-01T19:00')
    await user.type(within(dialog).getByLabelText('Ticket price (₹)'), '25.50')
    await user.type(within(dialog).getByLabelText('Seats'), '100')
    await user.click(within(dialog).getByRole('button', { name: 'Create event' }))

    expect(await row('Jazz Evening')).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    const [post] = fetchMock.mock.calls.filter(([, init]) => init?.method === 'POST')
    expect(JSON.parse(String(post[1]?.body))).toEqual({
      code: 'JAZZ-01',
      name: 'Jazz Evening',
      venue: 'Riverside Hall',
      category: 'concert',
      startsAt: '2030-04-01T19:00:00+00:00',
      ticketPriceCents: 2550,
      seatsAvailable: 100,
    })
  })

  it('shows a duplicate code on the Code field and keeps the form open', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent()]),
      'POST /api/events': () => jsonResponse(409, { detail: 'Event code already exists' }),
    })
    const { user } = renderApp('/admin')

    await user.click(await screen.findByRole('button', { name: 'New event' }))
    const dialog = screen.getByRole('dialog', { name: 'New event' })
    await user.type(within(dialog).getByLabelText('Code'), 'rock-01')
    await user.type(within(dialog).getByLabelText('Name'), 'Another Rock Night')
    await user.type(within(dialog).getByLabelText('Venue'), 'Main Hall')
    await user.selectOptions(within(dialog).getByLabelText('Category'), 'concert')
    setStartsAt(dialog, '2030-04-01T19:00')
    await user.type(within(dialog).getByLabelText('Ticket price (₹)'), '25')
    await user.type(within(dialog).getByLabelText('Seats'), '100')
    await user.click(within(dialog).getByRole('button', { name: 'Create event' }))

    const code = within(dialog).getByLabelText('Code')
    expect(await within(dialog).findByText('Event code already exists')).toBeInTheDocument()
    expect(code).toHaveAttribute('aria-invalid', 'true')
    expect(code).toHaveAccessibleDescription('Event code already exists')
    expect(code).toHaveValue('rock-01')
  })

  it('shows validation errors under their fields', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, []),
      'POST /api/events': () =>
        jsonResponse(422, {
          detail: [
            { type: 'value_error', loc: ['body', 'startsAt'], msg: 'Value error, Event must start in the future' },
            { type: 'missing', loc: ['body', 'ticketPriceCents'], msg: 'Field required' },
          ],
        }),
    })
    const { user } = renderApp('/admin')

    await user.click(await screen.findByRole('button', { name: 'New event' }))
    const dialog = screen.getByRole('dialog', { name: 'New event' })
    await user.click(within(dialog).getByRole('button', { name: 'Create event' }))

    expect(await within(dialog).findByText('Event must start in the future')).toBeInTheDocument()
    expect(within(dialog).getByLabelText('Starts at')).toHaveAccessibleDescription('Event must start in the future')
    expect(within(dialog).getByLabelText('Ticket price (₹)')).toHaveAccessibleDescription('Field required')
  })
})

describe('edit event', () => {
  it('starts from the current values and sends the editable fields only', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent()]),
      'PUT /api/events/1': ({ body }) => jsonResponse(200, { ...anEvent(), ...(body as object) }),
    })
    const { user } = renderApp('/admin')

    await openAction(user, 'Rock Night', 'Edit')
    const dialog = screen.getByRole('dialog', { name: 'Edit event' })
    expect(within(dialog).getByLabelText('Code')).toHaveValue('ROCK-01')
    expect(within(dialog).getByLabelText('Starts at')).toHaveValue('2030-03-01T19:00')
    expect(within(dialog).getByLabelText('Ticket price (₹)')).toHaveValue(25)
    expect(within(dialog).queryByLabelText('Seats')).not.toBeInTheDocument()

    const name = within(dialog).getByLabelText('Name')
    await user.clear(name)
    await user.type(name, 'Rock Night II')
    await user.click(within(dialog).getByRole('button', { name: 'Save changes' }))

    await screen.findByRole('article', { name: 'Rock Night' })
    const [put] = callsTo(fetchMock, 'PUT', '/api/events/1')
    expect(put).toBeDefined()
    const body = JSON.parse(String(fetchMock.mock.calls.find(([, init]) => init?.method === 'PUT')?.[1]?.body))
    expect(body).toEqual({
      code: 'ROCK-01',
      name: 'Rock Night II',
      venue: 'Main Hall',
      category: 'concert',
      startsAt: '2030-03-01T19:00:00+00:00',
      ticketPriceCents: 2500,
    })
  })
})

describe('add seats', () => {
  it('adds the seats and shows the new count', async () => {
    let seats = 98
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent({ seatsAvailable: seats })]),
      'POST /api/events/1/add-seats': ({ body }) => {
        seats += (body as { seats: number }).seats
        return jsonResponse(200, anEvent({ seatsAvailable: seats }))
      },
    })
    const { user } = renderApp('/admin')

    await openAction(user, 'Rock Night', 'Add seats')
    const dialog = screen.getByRole('dialog', { name: 'Add seats' })
    await user.type(within(dialog).getByLabelText('Seats to add'), '50')
    await user.click(within(dialog).getByRole('button', { name: 'Add seats' }))

    expect(await row('Rock Night')).toHaveTextContent('148 seats left')
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })
})

describe('delete event', () => {
  it('deletes after confirming', async () => {
    let events = [anEvent()]
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, events),
      'DELETE /api/events/1': () => {
        events = []
        return new Response(null, { status: 204 })
      },
    })
    const { user } = renderApp('/admin')

    await openAction(user, 'Rock Night', 'Delete')
    const dialog = screen.getByRole('dialog', { name: 'Delete Rock Night?' })
    await user.click(within(dialog).getByRole('button', { name: 'Delete event' }))

    expect(await screen.findByText(/no upcoming events/i)).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('explains in the dialog when the event has bookings', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent()]),
      'DELETE /api/events/1': () => jsonResponse(409, { detail: 'Event has bookings and cannot be deleted' }),
    })
    const { user } = renderApp('/admin')

    await openAction(user, 'Rock Night', 'Delete')
    const dialog = screen.getByRole('dialog', { name: 'Delete Rock Night?' })
    await user.click(within(dialog).getByRole('button', { name: 'Delete event' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Event has bookings and cannot be deleted')
    expect(within(dialog).queryByRole('button', { name: 'Delete event' })).not.toBeInTheDocument()
    expect(await row('Rock Night')).toBeInTheDocument()
  })
})
