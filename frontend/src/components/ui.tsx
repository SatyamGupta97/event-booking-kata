import { useId, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode } from 'react'

const labelText = 'font-mono text-[11px] uppercase tracking-[0.14em]'

type TextFieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string
  hint?: string
  error?: string
}

/** Label above, then the input, then either the error or the hint, wired up for screen readers. */
export function TextField({ label, hint, error, className = '', ...input }: TextFieldProps) {
  const id = useId()
  const noteId = `${id}-note`
  const note = error ?? hint
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <label htmlFor={id} className={labelText}>
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={note ? noteId : undefined}
        className="h-11 min-w-0 border-[1.5px] border-ink bg-card px-3 text-base text-ink aria-invalid:border-[3px]"
        {...input}
      />
      {note && (
        <p id={noteId} className={error ? 'text-sm font-semibold' : 'text-sm text-muted'}>
          {error && <span aria-hidden="true">✕ </span>}
          {note}
        </p>
      )}
    </div>
  )
}


const buttonBase =
  'inline-flex min-h-11 items-center justify-center gap-2 border-[1.5px] px-5 font-display text-[19px] font-bold uppercase tracking-[0.1em] cursor-pointer disabled:cursor-not-allowed disabled:border-dashed disabled:border-muted disabled:bg-transparent disabled:text-muted'

const buttonVariants = {
  // Vermilion means "click me": only the main actions (Sign in, Book, Confirm booking).
  primary: 'border-ink bg-vermilion text-white hover:bg-ink',
  ink: 'border-ink bg-ink text-paper hover:bg-muted',
  outline: 'border-ink bg-transparent text-ink hover:bg-ink hover:text-paper',
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof buttonVariants }

export function Button({ variant = 'primary', className = '', type = 'button', ...props }: ButtonProps) {
  return <button type={type} className={`${buttonBase} ${buttonVariants[variant]} ${className}`} {...props} />
}

/** Inverted ink box: the "printed notice" style for form-level errors. */
export function FormAlert({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="bg-ink px-3 py-2 font-mono text-[13px] text-paper">
      {children}
    </p>
  )
}

/** Dashed-outline notice: a problem with the current action, inside a dialog or a card. */
export function Notice({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="border-[1.5px] border-dashed border-ink px-3 py-2.5 text-[15px] leading-snug">
      {children}
    </p>
  )
}

export function PageHeading({ children }: { children: ReactNode }) {
  return <h1 className="font-display text-5xl leading-none font-extrabold uppercase">{children}</h1>
}
