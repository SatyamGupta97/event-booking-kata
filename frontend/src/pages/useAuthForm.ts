import { useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { GENERIC_MESSAGE } from '../api/errors'

/** Submit state shared by the auth forms: busy flag, form-level message, per-field errors. */
export function useAuthForm(action: (form: FormData) => Promise<void>) {
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState<string | null>(null)
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setMessage(null)
    setFieldErrors({})
    try {
      await action(new FormData(event.currentTarget))
    } catch (error) {
      if (error instanceof ApiError) {
        setFieldErrors(error.fieldErrors)
        if (Object.keys(error.fieldErrors).length === 0) setMessage(error.message)
      } else {
        setMessage(GENERIC_MESSAGE)
      }
      setBusy(false)
    }
  }

  return { busy, message, fieldErrors, onSubmit }
}
