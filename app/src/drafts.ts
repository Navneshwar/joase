import { isTauri } from '@tauri-apps/api/core'
import { getCurrentWindow } from '@tauri-apps/api/window'
import { api } from './api'

const waiting = new Map<string, string>()
let queue: Promise<unknown> = Promise.resolve(), timer = 0

/** Saves everything typed so far, in order. Fails if the last save failed, and keeps the text for the next try. */
export function flush(): Promise<void> {
  clearTimeout(timer)
  const run = queue.then(async () => {
    for (const [id, code] of [...waiting]) {
      await api(`/problems/${id}/draft`, 'PUT', { code })
      if (waiting.get(id) === code) waiting.delete(id)
    }
  })
  queue = run.catch(() => {})
  return run
}
export function keep(id: string, code: string, failed: (message: string) => void) {
  waiting.set(id, code)
  clearTimeout(timer)
  timer = window.setTimeout(() => flush().catch(e => failed(e.message)), 600)
}
/** The window waits for the last save, but never longer than two seconds. */
export function saveOnClose() {
  if (isTauri()) getCurrentWindow().onCloseRequested(() => Promise.race([flush().catch(() => {}), new Promise<void>(done => setTimeout(done, 2000))])).catch(() => {})
}
