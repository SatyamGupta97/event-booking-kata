import { vi } from 'vitest'

export function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

/** Replaces global fetch; every call answers 200 [] unless a test queues something else. */
export function mockFetch() {
  const fetchMock = vi.fn<typeof fetch>()
  fetchMock.mockImplementation(async () => jsonResponse(200, []))
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

export function requestBody(fetchMock: ReturnType<typeof mockFetch>, call: number): unknown {
  return JSON.parse(String(fetchMock.mock.calls[call][1]?.body))
}
