export type Role = 'USER' | 'ADMIN'
export type Session = { userId: number; role: Role; expiresAt: number }

const ROLES: readonly string[] = ['USER', 'ADMIN']

function decodePayload(token: string): Record<string, unknown> | null {
  const parts = token.split('.')
  if (parts.length !== 3) return null
  try {
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/')
    const payload: unknown = JSON.parse(atob(base64))
    return typeof payload === 'object' && payload !== null ? (payload as Record<string, unknown>) : null
  } catch {
    return null
  }
}

/**
 * Reads the claims the UI needs (who, which role, until when).
 * Display only: the signature is not checked here, the API checks it on every request.
 */
export function readSession(token: string, now: number = Date.now()): Session | null {
  const claims = decodePayload(token)
  if (!claims) return null

  const { sub, role, exp } = claims
  const userId = Number(sub)
  if (typeof sub !== 'string' || !Number.isInteger(userId)) return null
  if (typeof role !== 'string' || !ROLES.includes(role)) return null
  if (typeof exp !== 'number') return null

  const expiresAt = exp * 1000
  if (expiresAt <= now) return null
  return { userId, role: role as Role, expiresAt }
}
