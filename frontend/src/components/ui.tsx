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
        className="h-11 border-[1.5px] border-ink bg-card px-3 text-base text-ink aria-invalid:border-[3px]"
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

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'outline' }

const buttonBase =
  'inline-flex min-h-11 items-center justify-center gap-2 border-[1.5px] px-5 font-mono text-[13px] font-semibold uppercase tracking-[0.12em] cursor-pointer disabled:cursor-not-allowed disabled:border-dashed disabled:border-ink disabled:bg-transparent disabled:text-muted'

const buttonVariants = {
  // Vermilion is reserved for the main clickable action on a screen.
  primary: 'border-vermilion bg-vermilion text-white hover:border-ink hover:bg-ink',
  outline: 'border-ink bg-transparent text-ink hover:bg-ink hover:text-paper',
}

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

export function PageHeading({ children }: { children: ReactNode }) {
  return <h1 className="font-display text-5xl leading-none font-extrabold uppercase">{children}</h1>
}
