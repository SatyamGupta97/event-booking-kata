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

const pad = (value: number) => String(value).padStart(2, '0')

/**
 * datetime-local gives wall time with no zone ("2030-03-01T19:00"); the API needs an
 * aware time. Keep the wall time the admin typed and add their offset at that moment
 * (so DST is right): "2030-03-01T19:00:00+05:30".
 */
export function fromLocalInput(local: string): string {
  const [day, time] = local.split('T')
  const [year, month, date] = day.split('-').map(Number)
  const [hours, minutes] = time.split(':').map(Number)
  const offset = -new Date(year, month - 1, date, hours, minutes).getTimezoneOffset()
  const sign = offset < 0 ? '-' : '+'
  const abs = Math.abs(offset)
  return `${day}T${pad(hours)}:${pad(minutes)}:00${sign}${pad(Math.floor(abs / 60))}:${pad(abs % 60)}`
}

/** An instant from the API as the value a datetime-local input expects, in local time. */
export function toLocalInput(iso: string): string {
  const d = new Date(iso)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}
