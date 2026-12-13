export const NETWORK_MESSAGE = 'Could not reach the server. Check your connection and try again.'

export class ApiError extends Error {}

export async function apiRequest<T>(_path: string, _options: { method?: string; body?: unknown } = {}): Promise<T> {
  throw new Error('not implemented')
}
