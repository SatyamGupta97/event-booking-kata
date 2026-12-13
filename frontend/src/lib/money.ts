// The API's *Cents fields are the currency's minor unit: paise for rupees.
const rupees = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

export function formatCents(cents: number): string {
  return rupees.format(cents / 100)
}

export function formatTicketPrice(cents: number): string {
  return cents === 0 ? 'FREE' : formatCents(cents)
}
