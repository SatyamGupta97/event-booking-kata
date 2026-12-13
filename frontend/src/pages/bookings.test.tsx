import { screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { tokenStore } from '../api/token'
import { aBooking } from '../test/events'
import { fakeToken } from '../test/fakeToken'
import { callsTo, jsonResponse, mockFetch, serve } from '../test/http'
import { renderApp } from '../test/renderApp'

let fetchMock: ReturnType<typeof mockFetch>

beforeEach(() => {
  fetchMock = mockFetch()
  tokenStore.set(fakeToken())
})

function row(name: string) {
  return screen.findByRole('article', { name })
}

const anHourAgo = () => new Date(Date.now() - 3_600_000).toISOString()

describe('my bookings', () => {
  it('lists each booking with its event, tickets, total, status and booking time', async () => {
    serve(fetchMock, { 'GET /api/bookings/me': () => jsonResponse(200, [aBooking()]) })
    renderApp('/bookings')

    const rock = await row('Rock Night')
    expect(rock).toHaveTextContent('Main Hall')
    expect(rock).toHaveTextContent('Booked 13 Dec 2026, 10:00')
    expect(rock).toHaveTextContent('2 tickets')
    expect(rock).toHaveTextContent('₹50.00')
    expect(rock).toHaveTextContent('Confirmed')
  })

  it('offers Cancel only on confirmed bookings of events that have not started', async () => {
    serve(fetchMock, {
      'GET /api/bookings/me': () =>
        jsonResponse(200, [
          aBooking({ id: 1 }, { name: 'Upcoming Show' }),
          aBooking({ id: 2, status: 'CANCELLED' }, { name: 'Cancelled Show' }),
          aBooking({ id: 3 }, { name: 'Started Show', startsAt: anHourAgo() }),
        ]),
    })
    renderApp('/bookings')

    const upcoming = await row('Upcoming Show')
    const cancelled = await row('Cancelled Show')
    const started = await row('Started Show')
    expect(within(upcoming).getByRole('button', { name: 'Cancel booking' })).toBeEnabled()
    expect(within(cancelled).queryByRole('button', { name: 'Cancel booking' })).not.toBeInTheDocument()
    expect(cancelled).toHaveTextContent('Cancelled')
    expect(within(started).queryByRole('button', { name: 'Cancel booking' })).not.toBeInTheDocument()
    expect(started).toHaveTextContent(/event started/i)
  })

  it('cancels after confirming, and shows the booking as cancelled', async () => {
    serve(fetchMock, {
      'GET /api/bookings/me': () => jsonResponse(200, [aBooking()]),
      'POST /api/bookings/9/cancel': () => jsonResponse(200, { ...aBooking({ status: 'CANCELLED' }), event: undefined }),
    })
    const { user } = renderApp('/bookings')

    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Cancel booking' }))
    expect(callsTo(fetchMock, 'POST', '/api/bookings/9/cancel')).toHaveLength(0)
    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Yes, cancel' }))

    const rock = await row('Rock Night')
    expect(await within(rock).findByText('Cancelled')).toBeInTheDocument()
    expect(within(rock).queryByRole('button', { name: /cancel/i })).not.toBeInTheDocument()
    expect(callsTo(fetchMock, 'POST', '/api/bookings/9/cancel')).toHaveLength(1)
  })

  it('keeps the booking when the user changes their mind', async () => {
    serve(fetchMock, { 'GET /api/bookings/me': () => jsonResponse(200, [aBooking()]) })
    const { user } = renderApp('/bookings')

    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Cancel booking' }))
    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Keep' }))

    expect(within(await row('Rock Night')).getByRole('button', { name: 'Cancel booking' })).toBeInTheDocument()
    expect(callsTo(fetchMock, 'POST', '/api/bookings/9/cancel')).toHaveLength(0)
  })

  it('shows a refused cancel in the row', async () => {
    serve(fetchMock, {
      'GET /api/bookings/me': () => jsonResponse(200, [aBooking()]),
      'POST /api/bookings/9/cancel': () => jsonResponse(409, { detail: 'Event has already started' }),
    })
    const { user } = renderApp('/bookings')

    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Cancel booking' }))
    await user.click(within(await row('Rock Night')).getByRole('button', { name: 'Yes, cancel' }))

    expect(await within(await row('Rock Night')).findByRole('alert')).toHaveTextContent('Event has already started')
  })

  it('says so when there are no bookings', async () => {
    serve(fetchMock, { 'GET /api/bookings/me': () => jsonResponse(200, []) })
    renderApp('/bookings')

    expect(await screen.findByText(/no bookings yet/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /browse events/i })).toHaveAttribute('href', '/events')
  })
})
