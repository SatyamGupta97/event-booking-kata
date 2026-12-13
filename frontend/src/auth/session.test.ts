import { describe, expect, it } from 'vitest'
import { fakeToken } from '../test/fakeToken'
import { readSession } from './session'

const NOW = Date.parse('2026-12-13T12:00:00Z')
const IN_AN_HOUR = NOW / 1000 + 3600

describe('readSession', () => {
  it('reads the user id, role and expiry from the token', () => {
    const token = fakeToken({ sub: '42', role: 'ADMIN', exp: IN_AN_HOUR })

    expect(readSession(token, NOW)).toEqual({ userId: 42, role: 'ADMIN', expiresAt: IN_AN_HOUR * 1000 })
  })

  it('treats an expired token as logged out', () => {
    expect(readSession(fakeToken({ exp: NOW / 1000 }), NOW)).toBeNull()
  })

  it.each(['', 'not-a-token', 'a.b.c', fakeToken({ role: 'OWNER' })])(
    'treats a malformed token as logged out: %s',
    (token) => {
      expect(readSession(token, NOW)).toBeNull()
    },
  )
})
