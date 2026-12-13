import {
  useId,
  type ButtonHTMLAttributes,
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
} from 'react'

export const labelText = 'font-mono text-[11px] uppercase tracking-[0.14em]'
export const controlStyle =
  'h-11 min-w-0 border-[1.5px] border-ink bg-card px-3 text-base text-ink normal-case tracking-normal aria-invalid:border-[3px]'

/** The error under a field, or a hint when there is no error. */
export function FieldNote({ id, error, hint }: { id: string; error?: string; hint?: string }) {
  const note = error ?? hint
  if (!note) return null
  return (
    <p id={id} className={`font-sans text-sm tracking-normal normal-case ${error ? 'font-semibold' : 'text-muted'}`}>
      {error && <span aria-hidden="true">✕ </span>}
      {note}
    </p>
  )
}

type TextFieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string
  hint?: string
  error?: string
}

/** Label above, then the input, then either the error or the hint, wired up for screen readers. */
export function TextField({ label, hint, error, className = '', ...input }: TextFieldProps) {
  const id = useId()
  const noteId = `${id}-note`
  const hasNote = Boolean(error ?? hint)
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <label htmlFor={id} className={labelText}>
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={hasNote ? noteId : undefined}
        className={controlStyle}
        {...input}
      />
      <FieldNote id={noteId} error={error} hint={hint} />
    </div>
  )
}


const buttonBase =
  'inline-flex min-h-11 items-center justify-center gap-2 whitespace-nowrap border-[1.5px] px-5 font-display text-[19px] font-bold uppercase tracking-[0.1em] cursor-pointer disabled:cursor-not-allowed disabled:border-dashed disabled:border-muted disabled:bg-transparent disabled:text-muted'

const buttonVariants = {
  // Vermilion means "click me": only the main actions (Sign in, Book, Confirm booking).
  primary: 'border-ink bg-vermilion text-white hover:bg-ink',
  ink: 'border-ink bg-ink text-paper hover:bg-muted',
  outline: 'border-ink bg-transparent text-ink hover:bg-ink hover:text-paper',
}

type SelectFieldProps = SelectHTMLAttributes<HTMLSelectElement> & { label: string; error?: string }

export function SelectField({ label, error, className = '', children, ...select }: SelectFieldProps) {
  const id = useId()
  const noteId = `${id}-note`
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <label htmlFor={id} className={labelText}>
        {label}
      </label>
      <select
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? noteId : undefined}
        className={`${controlStyle} uppercase`}
        {...select}
      >
        {children}
      </select>
      <FieldNote id={noteId} error={error} />
    </div>
  )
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
