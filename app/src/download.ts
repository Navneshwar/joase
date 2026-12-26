import { shell } from './phone/shell'

/** Hands a text to the learner as a file. */
export function download(text: string, type: string, name: string) {
  if (shell) return shell.save(name, type, text)
  const url = URL.createObjectURL(new Blob([text], { type: `${type};charset=utf-8` }))
  Object.assign(document.createElement('a'), { href: url, download: name }).click()
  setTimeout(() => URL.revokeObjectURL(url), 10_000)
}
