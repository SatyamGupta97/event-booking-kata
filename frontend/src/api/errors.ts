export const GENERIC_MESSAGE = 'Something went wrong. Please try again.'

export type ParsedError = { message: string; fieldErrors: Record<string, string> }

export function parseErrorBody(_body: unknown): ParsedError {
  throw new Error('not implemented')
}
