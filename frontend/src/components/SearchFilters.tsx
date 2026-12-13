import { useState, type FormEvent } from 'react'
import { CATEGORIES, type Category, type SearchFilters as Filters } from '../api/events'
import { endOfDay, startOfDay } from '../lib/dates'
import { Button } from './ui'

const label = 'flex flex-col gap-1.5 font-mono text-[11px] uppercase tracking-[0.14em]'
const control = 'h-11 min-w-0 border-[1.5px] border-ink bg-card px-2.5 text-ink normal-case tracking-normal aria-invalid:border-[3px]'

function text(form: FormData, key: string): string | undefined {
  const value = String(form.get(key) ?? '').trim()
  return value === '' ? undefined : value
}

function cents(form: FormData, key: string): number | undefined {
  const value = text(form, key)
  return value === undefined ? undefined : Math.round(Number(value) * 100)
}

/** Reads the form into API filters; null when nothing is filled in (plain list). */
function readFilters(form: FormData): Filters | null {
  const from = text(form, 'from')
  const to = text(form, 'to')
  const filters: Filters = {
    name: text(form, 'name'),
    venue: text(form, 'venue'),
    category: text(form, 'category') as Category | undefined,
    from: from && startOfDay(from),
    to: to && endOfDay(to),
    minPriceCents: cents(form, 'min'),
    maxPriceCents: cents(form, 'max'),
  }
  return Object.values(filters).some((value) => value !== undefined) ? filters : null
}

type Props = {
  onSearch: (filters: Filters | null) => void
  fieldErrors: Record<string, string>
}

function FieldError({ id, message }: { id: string; message?: string }) {
  if (!message) return null
  return (
    <span id={id} className="font-sans text-sm font-semibold tracking-normal normal-case">
      <span aria-hidden="true">✕ </span>
      {message}
    </span>
  )
}

export function SearchFilters({ onSearch, fieldErrors }: Props) {
  const [open, setOpen] = useState(false)

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    onSearch(readFilters(new FormData(event.currentTarget)))
  }

  function invalid(key: string) {
    return fieldErrors[key] ? { 'aria-invalid': true, 'aria-describedby': `filter-${key}-error` } : {}
  }

  return (
    <div className="flex flex-col gap-3">
      <Button
        variant="outline"
        className="self-start sm:hidden"
        aria-expanded={open}
        aria-controls="event-filters"
        onClick={() => setOpen((value) => !value)}
      >
        Filters
      </Button>
      <form
        id="event-filters"
        role="search"
        aria-label="Search events"
        onSubmit={submit}
        onReset={() => onSearch(null)}
        className={`${open ? 'grid' : 'hidden'} grid-cols-2 items-end gap-3 border-[1.5px] border-ink bg-[#F7F1E3] p-4 sm:flex sm:flex-wrap`}
      >
        <label className={`${label} col-span-2 sm:flex-[2_1_200px]`}>
          Name
          <input name="name" type="text" placeholder="e.g. rock" className={control} {...invalid('name')} />
          <FieldError id="filter-name-error" message={fieldErrors.name} />
        </label>
        <label className={`${label} col-span-2 sm:flex-[2_1_180px]`}>
          Venue
          <input name="venue" type="text" placeholder="e.g. hall" className={control} {...invalid('venue')} />
          <FieldError id="filter-venue-error" message={fieldErrors.venue} />
        </label>
        <label className={`${label} col-span-2 sm:flex-[1_1_140px]`}>
          Category
          <select name="category" defaultValue="" className={`${control} uppercase`} {...invalid('category')}>
            <option value="">Any</option>
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
          <FieldError id="filter-category-error" message={fieldErrors.category} />
        </label>
        <label className={`${label} sm:flex-[1_1_130px]`}>
          From
          <input name="from" type="date" className={`${control} font-mono text-sm`} {...invalid('from')} />
          <FieldError id="filter-from-error" message={fieldErrors.from} />
        </label>
        <label className={`${label} sm:flex-[1_1_130px]`}>
          To
          <input name="to" type="date" className={`${control} font-mono text-sm`} {...invalid('to')} />
          <FieldError id="filter-to-error" message={fieldErrors.to} />
        </label>
        <label className={`${label} sm:flex-[1_1_96px]`}>
          Min $
          <input
            name="min"
            type="number"
            min="0"
            step="0.01"
            inputMode="decimal"
            placeholder="0"
            className={`${control} font-mono text-sm`}
            {...invalid('minPriceCents')}
          />
          <FieldError id="filter-minPriceCents-error" message={fieldErrors.minPriceCents} />
        </label>
        <label className={`${label} sm:flex-[1_1_96px]`}>
          Max $
          <input
            name="max"
            type="number"
            min="0"
            step="0.01"
            inputMode="decimal"
            placeholder="any"
            className={`${control} font-mono text-sm`}
            {...invalid('maxPriceCents')}
          />
          <FieldError id="filter-maxPriceCents-error" message={fieldErrors.maxPriceCents} />
        </label>
        <div className="col-span-2 flex gap-3">
          <Button type="submit" variant="ink" className="flex-1 sm:flex-none">
            Search
          </Button>
          <Button type="reset" variant="outline" className="flex-1 sm:flex-none">
            Clear
          </Button>
        </div>
      </form>
    </div>
  )
}
