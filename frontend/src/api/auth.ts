// Login hits /api/auth/login directly — this endpoint must stay reachable
// without a token, so it bypasses the /api/v2-prefixed client in client.ts.
import type { User } from './types'

export interface LoginResponse {
  token: string
  token_type: string
  expires_in: number
  user: User
}

export class LoginError extends Error {}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const res = await fetch('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })

  const body = await res.json()

  if (!res.ok || !body.success) {
    throw new LoginError(body.error || 'Login failed')
  }

  return body.data as LoginResponse
}
