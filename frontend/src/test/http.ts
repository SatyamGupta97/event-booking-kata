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

type Handler = (request: { url: URL; body: unknown }) => Response
type FetchMock = ReturnType<typeof mockFetch>

/** Answers by "METHOD /path" (query string ignored); unknown routes fail the test loudly. */
export function serve(fetchMock: FetchMock, routes: Record<string, Handler>) {
  fetchMock.mockImplementation(async (input, init) => {
    const url = new URL(String(input))
    const key = `${init?.method ?? 'GET'} ${url.pathname}`
    const handler = routes[key]
    if (!handler) throw new Error(`Unexpected request: ${key}`)
    return handler({ url, body: init?.body ? JSON.parse(String(init.body)) : undefined })
  })
}

export function callsTo(fetchMock: FetchMock, method: string, path: string): URL[] {
  return fetchMock.mock.calls
    .filter(([input, init]) => (init?.method ?? 'GET') === method && new URL(String(input)).pathname === path)
    .map(([input]) => new URL(String(input)))
}
