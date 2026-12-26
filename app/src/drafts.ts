import { isTauri } from '@tauri-apps/api/core'
import { getCurrentWindow } from '@tauri-apps/api/window'
import { api } from './api'

/** Path of the draft to its text. Interviews and reviews have drafts of their own. */
const waiting = new Map<string, string>()
let queue: Promise<unknown> = Promise.resolve(), timer = 0

/** Saves everything typed so far, in order. Fails if the last save failed, and keeps the text for the next try. */
export function flush(): Promise<void> {
  clearTimeout(timer)
  const run = queue.then(async () => {
    for (const [path, code] of [...waiting]) {
      await api(path, 'PUT', { code })
      if (waiting.get(path) === code) waiting.delete(path)
    }
  })
  queue = run.catch(() => {})
  return run
}
export function keep(id: string, code: string, failed: (message: string) => void, query = '') {
  waiting.set(`/problems/${id}/draft${query}`, code)
  clearTimeout(timer)
  timer = window.setTimeout(() => flush().catch(e => failed(e.message)), 600)
}
/** The window waits for the last save, but never longer than two seconds. */
export function saveOnClose() {
  // A phone may end an app any time after it left the screen.
  const now = () => { flush().catch(() => {}) }
  if (!isTauri()) { document.addEventListener('visibilitychange', now); Object.assign(window, { joasePause: now }) }
  if (isTauri()) getCurrentWindow().onCloseRequested(() => Promise.race([flush().catch(() => {}), new Promise<void>(done => setTimeout(done, 2000))])).catch(() => {})
}
