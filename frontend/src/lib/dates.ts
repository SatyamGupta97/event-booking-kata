const stubParts = new Intl.DateTimeFormat('en-GB', {
  weekday: 'short',
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
})

export type StubDate = { weekday: string; day: string; monthYear: string; time: string }

/** The pieces printed on a ticket stub, in the viewer's time zone. */
export function stubDate(iso: string): StubDate {
  const parts = Object.fromEntries(stubParts.formatToParts(new Date(iso)).map((p) => [p.type, p.value]))
  return {
    weekday: parts.weekday,
    day: parts.day,
    monthYear: `${parts.month} ${parts.year}`,
    time: `${parts.hour}:${parts.minute}`,
  }
}

export function oneLineDate(iso: string): string {
  const { weekday, day, monthYear, time } = stubDate(iso)
  return `${weekday} ${day} ${monthYear} · ${time}`
}

/** "GMT+5:30", "GMT", "PST"… whatever the browser calls the viewer's zone. */
export function localZoneName(): string {
  const part = new Intl.DateTimeFormat('en-GB', { timeZoneName: 'short' })
    .formatToParts(new Date())
    .find((p) => p.type === 'timeZoneName')
  return part?.value ?? 'local time'
}

/** "2030-03-01" from a date input → the first / last instant of that local day, as ISO. */
export function startOfDay(day: string): string {
  const [year, month, date] = day.split('-').map(Number)
  return new Date(year, month - 1, date).toISOString()
}

export function endOfDay(day: string): string {
  const [year, month, date] = day.split('-').map(Number)
  return new Date(year, month - 1, date, 23, 59, 59, 999).toISOString()
}

/** "13 Dec 2026, 10:00" in the viewer's time zone. */
export function dateTime(iso: string): string {
  const { day, monthYear, time } = stubDate(iso)
  return `${day} ${monthYear}, ${time}`
}

export function fromLocalInput(_local: string): string {
  throw new Error('not implemented')
}

export function toLocalInput(_iso: string): string {
  throw new Error('not implemented')
}
