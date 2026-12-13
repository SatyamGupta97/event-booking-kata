import { useCallback, useEffect, useState } from 'react'
import { ApiError } from './client'
import { GENERIC_MESSAGE } from './errors'

type Failure = { message: string; fieldErrors: Record<string, string> }
type State<T> = { data: T; loaded: boolean; error: Failure | null }

/**
 * Loads `request` on mount and whenever it changes (wrap it in useCallback).
 * On failure the previous data stays, so a refused search or reload keeps the list on screen.
 */
export function useApi<T>(request: () => Promise<T>, initial: T) {
  const [state, setState] = useState<State<T>>({ data: initial, loaded: false, error: null })
  const [version, setVersion] = useState(0)

  useEffect(() => {
    let current = true
    request().then(
      (data) => current && setState({ data, loaded: true, error: null }),
      (error: unknown) => {
        if (!current) return
        const failure =
          error instanceof ApiError
            ? { message: error.message, fieldErrors: error.fieldErrors }
            : { message: GENERIC_MESSAGE, fieldErrors: {} }
        setState((previous) => ({ ...previous, loaded: true, error: failure }))
      },
    )
    return () => {
      current = false
    }
  }, [request, version])

  const reload = useCallback(() => setVersion((value) => value + 1), [])
  const update = useCallback((change: (data: T) => T) => {
    setState((previous) => ({ ...previous, data: change(previous.data) }))
  }, [])

  return { ...state, reload, update }
}
