export const GENERIC_MESSAGE = 'Something went wrong. Please try again.'
const FIELDS_MESSAGE = 'Please fix the highlighted fields.'

export type ParsedError = { message: string; fieldErrors: Record<string, string> }

type ValidationIssue = { loc: (string | number)[]; msg: string }

// Containers FastAPI puts first in loc; a loc that is only one of these is model-level.
const LOCATIONS = new Set(['body', 'query', 'path'])

function isValidationIssue(value: unknown): value is ValidationIssue {
  if (typeof value !== 'object' || value === null) return false
  const { loc, msg } = value as Record<string, unknown>
  return Array.isArray(loc) && typeof msg === 'string'
}

function fromIssues(issues: ValidationIssue[]): ParsedError {
  const fieldErrors: Record<string, string> = {}
  const general: string[] = []

  for (const { loc, msg } of issues) {
    const field = loc.at(-1)
    const text = msg.replace(/^Value error, /, '')
    if (typeof field === 'string' && !LOCATIONS.has(field)) {
      fieldErrors[field] ??= text
    } else {
      general.push(text)
    }
  }

  const message = general.length > 0 ? general.join(' ') : FIELDS_MESSAGE
  return { message, fieldErrors }
}

export function parseErrorBody(body: unknown): ParsedError {
  const detail = typeof body === 'object' && body !== null ? (body as { detail?: unknown }).detail : undefined

  if (typeof detail === 'string' && detail.length > 0) {
    return { message: detail, fieldErrors: {} }
  }
  if (Array.isArray(detail) && detail.length > 0 && detail.every(isValidationIssue)) {
    return fromIssues(detail)
  }
  return { message: GENERIC_MESSAGE, fieldErrors: {} }
}
