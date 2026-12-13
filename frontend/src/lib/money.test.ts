import { describe, expect, it } from 'vitest'
import { formatCents, formatTicketPrice } from './money'

describe('formatCents', () => {
  it.each([
    [0, '₹0.00'],
    [5, '₹0.05'],
    [2500, '₹25.00'],
    [123456, '₹1,234.56'],
    [12345678, '₹1,23,456.78'],
  ])('formats %i paise as %s, grouped the Indian way', (cents, expected) => {
    expect(formatCents(cents)).toBe(expected)
  })
})

describe('formatTicketPrice', () => {
  it('shows free events as FREE', () => {
    expect(formatTicketPrice(0)).toBe('FREE')
  })

  it('shows paid events in rupees', () => {
    expect(formatTicketPrice(2500)).toBe('₹25.00')
  })
})
