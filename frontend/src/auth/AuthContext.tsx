import { createContext, use, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import * as authApi from '../api/auth'
import { onUnauthorized } from '../api/client'
import { tokenStore } from '../api/token'
import { readSession, type Session } from './session'

// Shown in the header only; the token does not carry the email.
const EMAIL_KEY = 'accountEmail'

type Account = Session & { email: string }

type AuthValue = {
  account: Account | null
  login: (credentials: authApi.Credentials) => Promise<void>
  register: (registration: authApi.Registration) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthValue | null>(null)

function loadAccount(): Account | null {
  const token = tokenStore.get()
  const session = token ? readSession(token) : null
  if (!session) {
    tokenStore.clear()
    localStorage.removeItem(EMAIL_KEY)
    return null
  }
  return { ...session, email: localStorage.getItem(EMAIL_KEY) ?? '' }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [account, setAccount] = useState<Account | null>(loadAccount)

  const logout = useCallback(() => {
    tokenStore.clear()
    localStorage.removeItem(EMAIL_KEY)
    setAccount(null)
  }, [])

  useEffect(() => onUnauthorized(logout), [logout])

  const login = useCallback(async (credentials: authApi.Credentials) => {
    const { access_token } = await authApi.login(credentials)
    tokenStore.set(access_token)
    localStorage.setItem(EMAIL_KEY, credentials.email)
    setAccount(loadAccount())
  }, [])

  const register = useCallback(
    async (registration: authApi.Registration) => {
      await authApi.register(registration)
      await login({ email: registration.email, password: registration.password })
    },
    [login],
  )

  const value = useMemo(() => ({ account, login, register, logout }), [account, login, register, logout])
  return <AuthContext value={value}>{children}</AuthContext>
}

export function useAuth(): AuthValue {
  const value = use(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthProvider')
  return value
}
