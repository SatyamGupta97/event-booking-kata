import { useEffect, useId, useRef, useState } from 'react'
import { Button } from './ui'

/** Phone header: the account email and Sign out behind one 44px button. */
export function AccountMenu({ email, onSignOut }: { email: string; onSignOut: () => void }) {
  const [open, setOpen] = useState(false)
  const panelId = useId()
  const root = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
    function onPointerDown(event: PointerEvent) {
      if (!root.current?.contains(event.target as Node)) setOpen(false)
    }
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') setOpen(false)
    }
    document.addEventListener('pointerdown', onPointerDown)
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('pointerdown', onPointerDown)
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [open])

  return (
    <div ref={root} className="relative">
      <button
        type="button"
        aria-label="Account"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen((value) => !value)}
        className={`flex size-11 cursor-pointer items-center justify-center border-[1.5px] border-ink ${
          open ? 'bg-ink text-paper' : ''
        }`}
      >
        <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8">
          <circle cx="10" cy="6.5" r="3.5" />
          <path d="M3 18c0-3.9 3.1-6.5 7-6.5s7 2.6 7 6.5" />
        </svg>
      </button>
      {open && (
        <div
          id={panelId}
          className="absolute top-full right-0 z-40 mt-2 flex w-64 flex-col gap-3 border-[1.5px] border-ink bg-card p-4"
        >
          <span className="font-mono text-[11px] tracking-[0.14em] text-muted uppercase">Signed in as</span>
          <span className="font-mono text-xs break-all uppercase">{email}</span>
          <Button variant="outline" onClick={onSignOut}>
            Sign out
          </Button>
        </div>
      )}
    </div>
  )
}
