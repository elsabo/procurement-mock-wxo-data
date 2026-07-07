import { useState } from 'react'
import type { FormEvent } from 'react'
import {
  Theme,
  Grid,
  Column,
  Stack,
  TextInput,
  PasswordInput,
  Button,
  InlineNotification,
  InlineLoading,
} from '@carbon/react'
import { useAuth } from '../auth/AuthContext'
import { LoginError } from '../api/auth'

export default function LoginPage() {
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setIsSubmitting(true)
    try {
      await login(email, password)
    } catch (err) {
      setError(err instanceof LoginError ? err.message : 'Unable to log in. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <Theme theme="g10">
      <Grid style={{ minHeight: '100vh', alignItems: 'center' }}>
        <Column sm={4} md={4} lg={{ span: 4, offset: 6 }}>
          <Stack gap={6}>
            <div>
              <h1 style={{ fontSize: '1.75rem', fontWeight: 400, margin: 0 }}>CEMEX</h1>
              <p style={{ color: 'var(--cds-text-secondary)', margin: 0 }}>Procurement System</p>
            </div>
            <form onSubmit={handleSubmit}>
              <Stack gap={5}>
                {error && (
                  <InlineNotification
                    kind="error"
                    title="Login failed"
                    subtitle={error}
                    hideCloseButton
                    lowContrast
                  />
                )}
                <TextInput
                  id="login-email"
                  type="email"
                  labelText="Email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  autoFocus
                />
                <PasswordInput
                  id="login-password"
                  labelText="Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <Button type="submit" disabled={isSubmitting} style={{ width: '100%', maxWidth: 'none' }}>
                  {isSubmitting ? <InlineLoading description="Logging in..." /> : 'Log in'}
                </Button>
              </Stack>
            </form>
          </Stack>
        </Column>
      </Grid>
    </Theme>
  )
}
