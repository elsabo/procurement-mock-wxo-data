// Thin wrapper around the Flask JSON API's authenticated /api/v2/* surface.
//
// Every /api/v2/* response follows one of:
//   list:   { success: true, data: T[], count: number }
//   single: { success: true, data: T, message?: string }
//   error:  { success: false, error: string }
// See app/routes/*.py — this envelope is consistent across all 11 entities.
// (The plain /api/* routes without the v2 prefix are left open for
// mcp_server and are not used by this SPA.)

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

type Envelope<T> =
  | { success: true; data: T; count?: number; message?: string }
  | { success: false; error: string }

let unauthorizedHandler: (() => void) | null = null

/** Registered by AuthContext so a 401 from any request can clear the session. */
export function setUnauthorizedHandler(fn: (() => void) | null) {
  unauthorizedHandler = fn
}

function getStoredToken(): string | null {
  try {
    const raw = localStorage.getItem('cemex_auth')
    if (!raw) return null
    return (JSON.parse(raw) as { token?: string }).token ?? null
  } catch {
    return null
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getStoredToken()
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(`/api/v2${path}`, {
    headers,
    ...init,
  })

  if (res.status === 401) {
    unauthorizedHandler?.()
  }

  // Some endpoints (e.g. relation removes) may return 204 with no body.
  const text = await res.text()
  const body = (text ? JSON.parse(text) : { success: true, data: undefined }) as Envelope<T>

  if (!res.ok || !body.success) {
    const message = !body.success ? body.error : `Request failed with status ${res.status}`
    throw new ApiError(message, res.status)
  }

  return body.data
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'POST', body: body !== undefined ? JSON.stringify(body) : undefined }),
  put: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PUT', body: body !== undefined ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
}

/** Build a query string from a filter object, dropping empty/undefined values. */
export function toQuery(params: Record<string, string | number | boolean | undefined | null>): string {
  const search = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === '') continue
    search.set(key, String(value))
  }
  const qs = search.toString()
  return qs ? `?${qs}` : ''
}
