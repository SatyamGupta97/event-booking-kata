import { Link, Navigate, useLocation } from 'react-router'
import { useAuth } from '../auth/AuthContext'
import { Button, FormAlert, TextField } from '../components/ui'
import { AuthCard } from './AuthCard'
import { useAuthForm } from './useAuthForm'

export function RegisterPage() {
  const { account, register } = useAuth()
  const location = useLocation()
  const from = (location.state as { from?: string } | null)?.from ?? '/events'
  const { busy, message, fieldErrors, onSubmit } = useAuthForm((form) =>
    register({
      name: String(form.get('name')),
      email: String(form.get('email')),
      password: String(form.get('password')),
    }),
  )

  if (account) return <Navigate to={from} replace />

  return (
    <AuthCard
      title="Create account"
      footer={
        <>
          Already registered?{' '}
          <Link to="/login" state={location.state} className="underline underline-offset-4">
            Sign in
          </Link>
        </>
      }
    >
      <form onSubmit={onSubmit} className="flex flex-col gap-5" noValidate>
        {message && <FormAlert>{message}</FormAlert>}
        <TextField label="Name" name="name" autoComplete="name" required error={fieldErrors.name} />
        <TextField label="Email" name="email" type="email" autoComplete="email" required error={fieldErrors.email} />
        <TextField
          label="Password"
          name="password"
          type="password"
          autoComplete="new-password"
          required
          hint="At least 8 characters"
          error={fieldErrors.password}
        />
        <Button type="submit" disabled={busy}>
          {busy ? 'Creating account…' : 'Create account'}
        </Button>
      </form>
    </AuthCard>
  )
}
