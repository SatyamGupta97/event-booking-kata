import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, apiRequest, NETWORK_MESSAGE, onUnauthorized } from './client'
import { tokenStore } from './token'

const fetchMock = vi.fn<typeof fetch>()

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function sentHeaders(): Headers {
  return new Headers(fetchMock.mock.calls[0][1]?.headers)
}

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockReset()
})

describe('apiRequest', () => {
  it('sends the stored token as a Bearer header', async () => {
    tokenStore.set('abc.def.ghi')
    fetchMock.mockResolvedValue(jsonResponse(200, []))

    await apiRequest('/api/bookings/me')

    expect(sentHeaders().get('Authorization')).toBe('Bearer abc.def.ghi')
  })

  it('sends no Authorization header without a token', async () => {
    fetchMock.mockResolvedValue(jsonResponse(200, []))

    await apiRequest('/api/events')

    expect(sentHeaders().has('Authorization')).toBe(false)
  })

  it('posts a JSON body and returns the parsed response', async () => {
    fetchMock.mockResolvedValue(jsonResponse(201, { id: 7, tickets: 2 }))

    const result = await apiRequest('/api/events/3/book', { method: 'POST', body: { tickets: 2 } })

    const [url, init] = fetchMock.mock.calls[0]
    expect(String(url)).toMatch(/\/api\/events\/3\/book$/)
    expect(init?.method).toBe('POST')
    expect(init?.body).toBe('{"tickets":2}')
    expect(sentHeaders().get('Content-Type')).toBe('application/json')
    expect(result).toEqual({ id: 7, tickets: 2 })
  })

  it('returns undefined for 204 No Content', async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 204 }))

    await expect(apiRequest('/api/events/3', { method: 'DELETE' })).resolves.toBeUndefined()
  })

  it('throws an ApiError carrying the status, message and field errors', async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(422, { detail: [{ type: 'missing', loc: ['body', 'name'], msg: 'Field required' }] }),
    )

    const error = await apiRequest('/api/events', { method: 'POST', body: {} }).catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({
      status: 422,
      message: 'Please fix the highlighted fields.',
      fieldErrors: { name: 'Field required' },
    })
  })

  it('throws an ApiError with status 0 when the server cannot be reached', async () => {
    fetchMock.mockRejectedValue(new TypeError('Failed to fetch'))

    const error = await apiRequest('/api/events').catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ status: 0, message: NETWORK_MESSAGE })
  })
})

describe('an expired or rejected token', () => {
  it('is cleared and reported when the API answers 401 to a request that sent it', async () => {
    tokenStore.set('expired.token.value')
    const listener = vi.fn()
    const unsubscribe = onUnauthorized(listener)
    fetchMock.mockResolvedValue(jsonResponse(401, { detail: 'Could not validate credentials' }))

    await apiRequest('/api/events').catch(() => undefined)
    unsubscribe()

    expect(tokenStore.get()).toBeNull()
    expect(listener).toHaveBeenCalledOnce()
  })
})
