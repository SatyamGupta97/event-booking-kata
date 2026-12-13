import { parseErrorBody } from './errors'
import { tokenStore } from './token'

export const NETWORK_MESSAGE = 'Could not reach the server. Check your connection and try again.'

const BASE_URL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')

export class ApiError extends Error {
  readonly status: number
  readonly fieldErrors: Record<string, string>

  constructor(status: number, message: string, fieldErrors: Record<string, string> = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fieldErrors = fieldErrors
  }
}

export type RequestOptions = { method?: string; body?: unknown }

export async function apiRequest<T>(path: string, { method = 'GET', body }: RequestOptions = {}): Promise<T> {
  const headers = new Headers()
  const token = tokenStore.get()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (body !== undefined) headers.set('Content-Type', 'application/json')

  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, NETWORK_MESSAGE)
  }

  if (response.status === 204) return undefined as T

  const data: unknown = await response.json().catch(() => null)
  if (response.status === 401 && token) {
    tokenStore.clear()
    unauthorizedListeners.forEach((listener) => listener())
  }
  if (!response.ok) {
    const { message, fieldErrors } = parseErrorBody(data)
    throw new ApiError(response.status, message, fieldErrors)
  }
  return data as T
}

const unauthorizedListeners = new Set<() => void>()

/** Called when the API rejects the stored token (expired or revoked). Returns an unsubscribe. */
export function onUnauthorized(listener: () => void): () => void {
  unauthorizedListeners.add(listener)
  return () => unauthorizedListeners.delete(listener)
}
