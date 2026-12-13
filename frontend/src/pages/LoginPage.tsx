import { Link, Navigate, useLocation } from 'react-router'
import { useAuth } from '../auth/useAuth'
import { Button, FormAlert, TextField } from '../components/ui'
import { AuthCard } from './AuthCard'
import { useFormSubmit } from '../components/useFormSubmit'

export function LoginPage() {
  const { account, login } = useAuth()
  const location = useLocation()
  const from = (location.state as { from?: string } | null)?.from ?? '/events'
  const { busy, message, fieldErrors, onSubmit } = useFormSubmit((form) =>
    login({ email: String(form.get('email')), password: String(form.get('password')) }),
  )

  if (account) return <Navigate to={from} replace />

  return (
    <AuthCard
      title="Sign in"
      footer={
        <>
          No account?{' '}
          <Link to="/register" state={location.state} className="underline underline-offset-4">
            Create one
          </Link>
        </>
      }
    >
      <form onSubmit={onSubmit} className="flex flex-col gap-5" noValidate>
        {message && <FormAlert>{message}</FormAlert>}
        <TextField label="Email" name="email" type="email" autoComplete="email" required error={fieldErrors.email} />
        <TextField
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
          error={fieldErrors.password}
        />
        <Button type="submit" disabled={busy}>
          {busy ? 'Signing in…' : 'Sign in'}
        </Button>
      </form>
    </AuthCard>
  )
}
