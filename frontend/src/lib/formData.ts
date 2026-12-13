/** Trimmed text, or undefined when blank, so the API reports the field as missing. */
export function formText(form: FormData, key: string): string | undefined {
  const value = String(form.get(key) ?? '').trim()
  return value === '' ? undefined : value
}

export function formNumber(form: FormData, key: string): number | undefined {
  const value = formText(form, key)
  return value === undefined ? undefined : Number(value)
}

/** A rupee amount typed in the form, as the API's paise. */
export function formPaise(form: FormData, key: string): number | undefined {
  const rupees = formNumber(form, key)
  return rupees === undefined ? undefined : Math.round(rupees * 100)
}
