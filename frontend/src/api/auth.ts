import { apiRequest } from './client'

export type Credentials = { email: string; password: string }
export type Registration = Credentials & { name: string }
export type User = { id: number; name: string; email: string; role: string }

export function login(credentials: Credentials) {
  return apiRequest<{ access_token: string; token_type: string }>('/api/auth/login', {
    method: 'POST',
    body: credentials,
  })
}

export function register(registration: Registration) {
  return apiRequest<User>('/api/auth/register', { method: 'POST', body: registration })
}
