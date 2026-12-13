import type { ReactNode } from 'react'
import { Navigate } from 'react-router'
import { useAuth } from './useAuth'

/** Hides admin screens from regular users. The API still enforces the role on every call. */
export function RequireAdmin({ children }: { children: ReactNode }) {
  const { account } = useAuth()
  if (account?.role !== 'ADMIN') return <Navigate to="/events" replace />
  return children
}
