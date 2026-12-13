import { useCallback, useId, useRef, useState } from 'react'
import { useDismiss } from '../useDismiss'

export type EventAction = 'edit' | 'seats' | 'delete'

const ITEMS: { action: EventAction; label: string }[] = [
  { action: 'edit', label: 'Edit' },
  { action: 'seats', label: 'Add seats' },
  { action: 'delete', label: 'Delete' },
]

/** The ⋯ button on an admin row. */
export function ActionsMenu({ eventName, onSelect }: { eventName: string; onSelect: (action: EventAction) => void }) {
  const [open, setOpen] = useState(false)
  const panelId = useId()
  const root = useRef<HTMLDivElement>(null)
  useDismiss(open, useCallback(() => setOpen(false), []), root)

  return (
    <div ref={root} className="relative">
      <button
        type="button"
        aria-label={`Actions for ${eventName}`}
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen((value) => !value)}
        className={`flex size-11 cursor-pointer items-center justify-center border-[1.5px] border-ink font-mono text-xl leading-none ${
          open ? 'bg-ink text-paper' : ''
        }`}
      >
        <span aria-hidden="true">⋯</span>
      </button>
      {open && (
        <div
          id={panelId}
          className="absolute top-full right-0 z-40 mt-2 flex w-44 flex-col border-[1.5px] border-ink bg-card"
        >
          {ITEMS.map(({ action, label }) => (
            <button
              key={action}
              type="button"
              onClick={() => {
                setOpen(false)
                onSelect(action)
              }}
              className="min-h-11 cursor-pointer border-b border-ink px-4 text-left font-mono text-[13px] tracking-[0.08em] uppercase last:border-b-0 hover:bg-ink hover:text-paper"
            >
              {label}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
