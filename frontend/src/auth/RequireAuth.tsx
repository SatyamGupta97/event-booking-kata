import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router'
import { useAuth } from './AuthContext'

export function RequireAuth({ children }: { children: ReactNode }) {
  const { account } = useAuth()
  const location = useLocation()
  if (!account) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  return children
}
