export type Role = 'USER' | 'ADMIN'
export type Session = { userId: number; role: Role; expiresAt: number }

export function readSession(_token: string, _now: number = Date.now()): Session | null {
  throw new Error('not implemented')
}
