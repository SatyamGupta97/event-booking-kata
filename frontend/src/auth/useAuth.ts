import { createContext, use } from 'react'
import type { Credentials, Registration } from '../api/auth'
import type { Session } from './session'

export type Account = Session & { email: string }

export type AuthValue = {
  account: Account | null
  login: (credentials: Credentials) => Promise<void>
  register: (registration: Registration) => Promise<void>
  logout: () => void
}

export const AuthContext = createContext<AuthValue | null>(null)

export function useAuth(): AuthValue {
  const value = use(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthProvider')
  return value
}
