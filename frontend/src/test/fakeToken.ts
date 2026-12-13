function base64Url(value: object): string {
  return btoa(JSON.stringify(value)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
}

/** An unsigned JWT-shaped token: the frontend only reads claims, the API verifies them. */
export function fakeToken(claims: { sub?: string; role?: string; exp?: number } = {}): string {
  const payload = { sub: '1', role: 'USER', exp: Math.floor(Date.now() / 1000) + 3600, ...claims }
  return `${base64Url({ alg: 'HS256', typ: 'JWT' })}.${base64Url(payload)}.signature`
}
