import { screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { tokenStore } from '../api/token'
import { anEvent } from '../test/events'
import { fakeToken } from '../test/fakeToken'
import { callsTo, jsonResponse, mockFetch, serve } from '../test/http'
import { renderApp } from '../test/renderApp'

let fetchMock: ReturnType<typeof mockFetch>

beforeEach(() => {
  fetchMock = mockFetch()
  tokenStore.set(fakeToken())
})

function card(name: string) {
  return screen.findByRole('article', { name })
}

describe('event list', () => {
  it('shows each upcoming event as a card with a Book button', async () => {
    serve(fetchMock, { 'GET /api/events': () => jsonResponse(200, [anEvent()]) })
    renderApp('/events')

    const rock = await card('Rock Night')
    expect(rock).toHaveTextContent('Main Hall')
    expect(rock).toHaveTextContent('concert · ROCK-01')
    expect(rock).toHaveTextContent('$25.00')
    expect(rock).toHaveTextContent('98 seats left')
    expect(within(rock).getByRole('button', { name: 'Book' })).toBeEnabled()
  })

  it('disables booking for a sold-out event', async () => {
    serve(fetchMock, { 'GET /api/events': () => jsonResponse(200, [anEvent({ seatsAvailable: 0 })]) })
    renderApp('/events')

    const rock = await card('Rock Night')
    expect(within(rock).getByRole('button', { name: 'Sold out' })).toBeDisabled()
    expect(within(rock).queryByRole('button', { name: 'Book' })).not.toBeInTheDocument()
  })

  it('disables booking for an event that has already started', async () => {
    const aMinuteAgo = new Date(Date.now() - 60_000).toISOString()
    serve(fetchMock, { 'GET /api/events': () => jsonResponse(200, [anEvent({ startsAt: aMinuteAgo })]) })
    renderApp('/events')

    const rock = await card('Rock Night')
    expect(within(rock).getByRole('button', { name: 'Already started' })).toBeDisabled()
    expect(within(rock).queryByRole('button', { name: 'Book' })).not.toBeInTheDocument()
  })

  it('says so when there are no events', async () => {
    serve(fetchMock, { 'GET /api/events': () => jsonResponse(200, []) })
    renderApp('/events')

    expect(await screen.findByText(/no events/i)).toBeInTheDocument()
  })
})

describe('search', () => {
  it('sends the filled-in filters, with dollars as cents and dates as whole days', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, []),
      'GET /api/events/search': () => jsonResponse(200, [anEvent({ name: 'Rock Matinee' })]),
    })
    const { user } = renderApp('/events')

    await user.type(await screen.findByLabelText('Name'), 'rock')
    await user.selectOptions(screen.getByLabelText('Category'), 'concert')
    await user.type(screen.getByLabelText('From'), '2030-03-01')
    await user.type(screen.getByLabelText('To'), '2030-03-31')
    await user.type(screen.getByLabelText('Min $'), '10')
    await user.type(screen.getByLabelText('Max $'), '50.5')
    await user.click(screen.getByRole('button', { name: 'Search' }))

    expect(await card('Rock Matinee')).toBeInTheDocument()
    const [url] = callsTo(fetchMock, 'GET', '/api/events/search')
    expect(Object.fromEntries(url.searchParams)).toEqual({
      name: 'rock',
      category: 'concert',
      from: '2030-03-01T00:00:00.000Z',
      to: '2030-03-31T23:59:59.999Z',
      minPriceCents: '1000',
      maxPriceCents: '5050',
    })
  })

  it('shows the API message when the filters are rejected', async () => {
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, []),
      'GET /api/events/search': () =>
        jsonResponse(422, {
          detail: [{ type: 'value_error', loc: ['query'], msg: "Value error, 'from' must not be after 'to'" }],
        }),
    })
    const { user } = renderApp('/events')

    await user.type(await screen.findByLabelText('From'), '2030-04-01')
    await user.type(screen.getByLabelText('To'), '2030-03-01')
    await user.click(screen.getByRole('button', { name: 'Search' }))

    expect(await screen.findByRole('alert')).toHaveTextContent("'from' must not be after 'to'")
  })
})

describe('book modal', () => {
  it('starts at one ticket, stays within the seats left and shows the live total', async () => {
    serve(fetchMock, { 'GET /api/events': () => jsonResponse(200, [anEvent({ seatsAvailable: 3 })]) })
    const { user } = renderApp('/events')

    await user.click(within(await card('Rock Night')).getByRole('button', { name: 'Book' }))
    const dialog = screen.getByRole('dialog', { name: 'Rock Night' })
    const fewer = within(dialog).getByRole('button', { name: 'One ticket fewer' })
    const more = within(dialog).getByRole('button', { name: 'One ticket more' })

    expect(within(dialog).getByRole('status')).toHaveTextContent('1')
    expect(fewer).toBeDisabled()

    await user.click(more)
    await user.click(more)

    expect(within(dialog).getByRole('status')).toHaveTextContent('3')
    expect(more).toBeDisabled()
    expect(dialog).toHaveTextContent('3 × $25.00')
    expect(dialog).toHaveTextContent('$75.00')
  })

  it('books the chosen tickets, confirms, and refreshes the seats', async () => {
    let seats = 98
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent({ seatsAvailable: seats })]),
      'POST /api/events/1/book': ({ body }) => {
        seats -= (body as { tickets: number }).tickets
        return jsonResponse(201, {
          id: 9, eventId: 1, tickets: 2, totalPriceCents: 5000, status: 'CONFIRMED', bookedAt: '2026-12-13T10:00:00Z',
        })
      },
    })
    const { user } = renderApp('/events')

    await user.click(within(await card('Rock Night')).getByRole('button', { name: 'Book' }))
    const dialog = screen.getByRole('dialog', { name: 'Rock Night' })
    await user.click(within(dialog).getByRole('button', { name: 'One ticket more' }))
    await user.click(within(dialog).getByRole('button', { name: 'Confirm booking' }))

    expect(await within(dialog).findByText(/booked/i)).toBeInTheDocument()
    expect(dialog).toHaveTextContent('$50.00')
    expect(within(dialog).getByRole('link', { name: /my bookings/i })).toHaveAttribute('href', '/bookings')
    expect(await card('Rock Night')).toHaveTextContent('96 seats left')
  })

  it('shows a 409 inside the modal and updates the seats left', async () => {
    let seats = 5
    serve(fetchMock, {
      'GET /api/events': () => jsonResponse(200, [anEvent({ seatsAvailable: seats })]),
      'POST /api/events/1/book': () => {
        seats = 2
        return jsonResponse(409, { detail: 'Not enough seats available' })
      },
    })
    const { user } = renderApp('/events')

    await user.click(within(await card('Rock Night')).getByRole('button', { name: 'Book' }))
    const dialog = screen.getByRole('dialog', { name: 'Rock Night' })
    const more = within(dialog).getByRole('button', { name: 'One ticket more' })
    await user.click(more)
    await user.click(more)
    await user.click(more)
    await user.click(within(dialog).getByRole('button', { name: 'Confirm booking' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Not enough seats available')
    expect(await within(dialog).findByText('2 seats left')).toBeInTheDocument()
    expect(within(dialog).getByRole('status')).toHaveTextContent('2')
  })
})
