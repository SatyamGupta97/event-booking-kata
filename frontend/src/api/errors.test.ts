import { describe, expect, it } from 'vitest'
import { GENERIC_MESSAGE, parseErrorBody } from './errors'

describe('parseErrorBody', () => {
  it('uses a string detail as the message', () => {
    expect(parseErrorBody({ detail: 'Not enough seats available' })).toEqual({
      message: 'Not enough seats available',
      fieldErrors: {},
    })
  })

  it('maps a 422 detail list to field errors keyed by the last loc part', () => {
    const body = {
      detail: [
        { type: 'greater_than_equal', loc: ['body', 'tickets'], msg: 'Input should be greater than or equal to 1' },
        { type: 'missing', loc: ['body', 'ticketPriceCents'], msg: 'Field required' },
      ],
    }

    expect(parseErrorBody(body)).toEqual({
      message: 'Please fix the highlighted fields.',
      fieldErrors: {
        tickets: 'Input should be greater than or equal to 1',
        ticketPriceCents: 'Field required',
      },
    })
  })

  it('uses a model-level validation error as the message, without the "Value error" prefix', () => {
    const body = {
      detail: [{ type: 'value_error', loc: ['query'], msg: 'Value error, from must not be after to' }],
    }

    expect(parseErrorBody(body)).toEqual({
      message: 'from must not be after to',
      fieldErrors: {},
    })
  })

  it.each([null, 'Internal Server Error', {}, { detail: 42 }, { detail: [] }])(
    'falls back to a generic message for an unexpected body: %j',
    (body) => {
      expect(parseErrorBody(body)).toEqual({ message: GENERIC_MESSAGE, fieldErrors: {} })
    },
  )
})
