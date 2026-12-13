import { describe, expect, it, vi } from 'vitest'
import { fromLocalInput, toLocalInput } from './dates'

describe('fromLocalInput', () => {
  // datetime-local gives "2030-03-01T19:00" with no zone; the API 422s on that.
  it.each([
    ['UTC', '2030-03-01T19:00', '2030-03-01T19:00:00+00:00'],
    ['Asia/Kolkata', '2030-03-01T19:00', '2030-03-01T19:00:00+05:30'],
    ['America/New_York', '2030-07-01T09:30', '2030-07-01T09:30:00-04:00'],
    ['America/New_York', '2030-01-01T09:30', '2030-01-01T09:30:00-05:00'],
  ])('in %s turns %s into %s', (zone, local, iso) => {
    vi.stubEnv('TZ', zone)
    expect(fromLocalInput(local)).toBe(iso)
  })
})

describe('toLocalInput', () => {
  it('shows a stored instant as the viewer’s local wall time for the input', () => {
    vi.stubEnv('TZ', 'Asia/Kolkata')
    expect(toLocalInput('2030-03-01T13:30:00Z')).toBe('2030-03-01T19:00')
  })
})
