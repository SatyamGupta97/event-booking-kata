const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

export function formatCents(cents: number): string {
  return dollars.format(cents / 100)
}

export function formatTicketPrice(cents: number): string {
  return cents === 0 ? 'FREE' : formatCents(cents)
}
