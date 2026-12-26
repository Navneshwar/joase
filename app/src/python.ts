/** Writes a JSON value the way Python shows it. */
export function py(value: unknown): string {
  if (value === null || value === undefined) return 'None'
  if (value === true) return 'True'
  if (value === false) return 'False'
  if (Array.isArray(value)) return `[${value.map(py).join(', ')}]`
  if (typeof value === 'object') return `{${Object.entries(value).map(([k, v]) => `${py(k)}: ${py(v)}`).join(', ')}}`
  return JSON.stringify(value)
}
/** The help page that explains an error message. */
export function pageFor(error: string): string | null {
  const known: [RegExp, string][] = [[/^IndexError/, 'err-indexerror'], [/has no attribute/, 'err-attribute'], [/^TypeError/, 'err-typeerror'], [/^KeyError/, 'err-keyerror'], [/^(NameError|UnboundLocalError)/, 'err-nameerror'],
    [/^(SyntaxError|IndentationError|TabError)/, 'err-syntax'], [/^RecursionError/, 'err-recursion'], [/^Time limit/, 'err-timeout'], [/no such column|ambiguous column/, 'sqlerr-column'], [/misuse of/, 'sqlerr-aggregate'], [/syntax error|incomplete input/, 'sqlerr-syntax']]
  return known.find(([pattern]) => pattern.test(error))?.[1] ?? null
}
/** Long inputs are cut, so one huge test cannot fill the screen. */
export const brief = (text: string) => (text.length > 400 ? `${text.slice(0, 400)} … (${text.length} characters)` : text)
export const inputs = (names: string[], args: unknown[]) => brief(args.map((a, i) => `${names[i] ?? 'input'} = ${py(a)}`).join(', '))
