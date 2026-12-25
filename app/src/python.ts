/** Writes a JSON value the way Python shows it. */
export function py(value: unknown): string {
  if (value === null || value === undefined) return 'None'
  if (value === true) return 'True'
  if (value === false) return 'False'
  if (Array.isArray(value)) return `[${value.map(py).join(', ')}]`
  if (typeof value === 'object') return `{${Object.entries(value).map(([k, v]) => `${py(k)}: ${py(v)}`).join(', ')}}`
  return JSON.stringify(value)
}
/** Long inputs are cut, so one huge test cannot fill the screen. */
export const brief = (text: string) => (text.length > 400 ? `${text.slice(0, 400)} … (${text.length} characters)` : text)
export const inputs = (names: string[], args: unknown[]) => brief(args.map((a, i) => `${names[i] ?? 'input'} = ${py(a)}`).join(', '))
