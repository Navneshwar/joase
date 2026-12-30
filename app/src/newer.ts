import { Channel, invoke, isTauri } from '@tauri-apps/api/core'
import { PHONE } from './phone/host'
import { shell } from './phone/shell'

/** The same name as in phone/sw.js. */
export const BUTTON = 'update-only-by-button'
export const CAN_UPDATE = PHONE || isTauri()
type Tell = (text: string, share?: number) => void
interface PhoneUpdate { state: 'none' | 'looking' | 'loading' | 'installing' | 'newest' | 'broken'; done: number; total: number; note: string }

const percent = (done: number, total?: number | null) => total ? Math.min(1, done / total) : undefined

/** Looks for a newer version and installs it. Nothing else in JOASE ever starts this. True means that this version is already the newest. */
export async function update(tell: Tell): Promise<boolean> {
  tell('Looking for a new version.')
  if (shell) return phone(tell)
  if (isTauri()) {
    const progress = new Channel<[number, number | null]>()
    progress.onmessage = ([done, total]) => tell('Downloading the new version. JOASE then closes and opens again by itself.', percent(done, total))
    await invoke('update', { progress })
    return true
  }
  return browser(tell)
}

async function phone(tell: Tell) {
  shell!.update()
  for (;;) {
    await new Promise(done => setTimeout(done, 400))
    const now = JSON.parse(shell!.updateState()) as PhoneUpdate
    if (now.state === 'newest') return true
    if (now.state === 'broken') throw new Error(now.note)
    if (now.state === 'loading') tell('Downloading the new version.', percent(now.done, now.total))
    if (now.state === 'installing') tell('Android now asks if you want to update JOASE.')
  }
}

async function browser(tell: Tell) {
  const mine = await navigator.serviceWorker.getRegistration()
  if (!mine) throw new Error('Open JOASE again, then press the button once more.')
  // The browser may have begun to look by itself a moment before the press. That attempt can still be refused, so there is a second one,
  // or it can finish first, and then only the page has to open again.
  let took = false
  const over = () => { took = true }
  navigator.serviceWorker.addEventListener('controllerchange', over)
  const before = mine.active
  await caches.delete(BUTTON)
  try {
    for (let tries = 0; tries < 3; tries++) {
      await mine.update().catch(() => { throw new Error('JOASE could not reach its website. Check your internet and try again.') })
      const fresh = mine.installing ?? mine.waiting
      if (!fresh && !took && mine.active === before) return true
      tell('Downloading the new version. The page then opens again by itself.')
      const done = !fresh || await new Promise<boolean>(end => {
        const look = () => { if (fresh.state === 'activated') end(true); if (fresh.state === 'redundant') end(false) }
        fresh.addEventListener('statechange', look)
        look()
      })
      if (done) { location.reload(); return await new Promise<boolean>(() => {}) }
    }
    throw new Error('The download did not arrive complete, so nothing was changed. Try again.')
  } finally { navigator.serviceWorker.removeEventListener('controllerchange', over); await caches.open(BUTTON) }
}
