/** Runs JOASE without a server: starts the Python worker, passes requests to it, and watches over learner code. */
import { BUTTON } from '../newer'
import { answer } from './shell'

export const PHONE = import.meta.env.MODE === 'phone'
const BASE = new URL('./', document.baseURI).href

interface Learner { worker: Worker; ready: Promise<void>; runs: number }
const calls = new Map<number, (r: { status: number; text: string }) => void>()
let engine: Promise<Worker> | null = null, spare: Learner | null = null, next = 0

function learner(): Learner {
  const worker = new Worker(new URL('./learner.worker.ts', import.meta.url), { type: 'module' })
  const ready = new Promise<void>((done, fail) => worker.addEventListener('message', function first({ data: m }) { if (m.t !== 'ready' && m.t !== 'broken') return; worker.removeEventListener('message', first); if (m.t === 'ready') done(); else fail(new Error(m.text)) }))
  ready.catch(() => {})
  worker.postMessage({ t: 'start', base: BASE })
  return { worker, ready, runs: 0 }
}

/** One run. A run that hangs or floods the screen loses its worker, and a new one takes over. */
async function run(payload: string, seconds: number) {
  const mine = spare ??= learner(), files: Record<string, string> = {}
  let next: Learner | null = null
  let output = '', issue: string | null = null, ms = seconds * 1000, stale = false
  try {
    await mine.ready
    await new Promise<void>(done => {
      const clock = setTimeout(() => { issue = 'timeout'; stale = true; done() }, seconds * 1000)
      // Probably an endless loop. Its successor starts now, so that the next run need not wait.
      setTimeout(() => { if (spare === mine && ms === seconds * 1000 && !issue) next = learner() }, 3000)
      mine.worker.onmessage = ({ data: m }) => {
        if (m.t === 'out') output = (output + String(m.text)).slice(0, 65536)
        if (m.t === 'file') { if (String(m.name).startsWith('case-')) for (const k of Object.keys(files)) if (k.startsWith('case-')) delete files[k]; files[String(m.name)] = String(m.text) }
        if (m.t === 'flood') { issue = 'output'; stale = true }
        if (m.t === 'end') { ms = Number(m.ms); if (m.deep) issue = 'deep'; stale ||= !!m.stale }
        if (m.t === 'flood' || m.t === 'end') { clearTimeout(clock); done() }
      }
      mine.worker.onerror = () => { stale = true; clearTimeout(clock); done() }
      mine.worker.postMessage({ t: 'run', payload })
    })
  } catch { stale = true }
  if (stale || ++mine.runs > 60) { mine.worker.terminate(); spare = next ?? learner() } else (next as Learner | null)?.worker.terminate()
  return JSON.stringify({ output, issue, ms, files })
}

async function begin() {
  if (!('serviceWorker' in navigator)) throw new Error('This browser is too old for JOASE. Update it, or use Chrome.')
  await navigator.serviceWorker.register(`${BASE}sw.js`)
  if (!navigator.serviceWorker.controller) await new Promise<void>((done, fail) => { navigator.serviceWorker.addEventListener('controllerchange', () => done(), { once: true }); setTimeout(() => navigator.serviceWorker.controller ? done() : fail(new Error('JOASE could not start its helper. Close the app and open it again.')), 15_000) })
  await caches.open(BUTTON)
  // Two open pages would overwrite each other's progress.
  await new Promise<void>((done, fail) => { navigator.locks.request('joase', { ifAvailable: true }, lock => { if (!lock) { fail(new Error('JOASE is already open in another tab. Use that one.')); return } done(); return new Promise(() => {}) }) })
  navigator.storage?.persist?.().catch(() => {})
  const worker = new Worker(new URL('./engine.worker.ts', import.meta.url), { type: 'module' })
  await new Promise<void>((done, fail) => {
    worker.onerror = () => fail(new Error('JOASE could not start. Close it and open it again.'))
    worker.onmessage = async ({ data: m }) => {
      if (m.t === 'ready') done()
      else if (m.t === 'broken') fail(new Error(m.text))
      else if (m.t === 'done') { calls.get(m.id)?.(m); calls.delete(m.id) }
      else if (m.t === 'run') { const text = await run(m.payload, m.seconds); navigator.serviceWorker.controller?.postMessage({ id: m.id, text }) }
      else if (m.t === 'ask') answer(m.path, m.body).then(text => worker.postMessage({ t: 'answer', id: m.id, text }), e => worker.postMessage({ t: 'answer', id: m.id, error: String(e?.message ?? e) }))
    }
    worker.postMessage({ t: 'start', base: BASE })
  })
  spare ??= learner()
  return worker
}

export async function phoneCall(path: string, method: string, body?: unknown): Promise<{ status: number; text: string }> {
  const worker = await (engine ??= begin().catch(e => { engine = null; throw e }))
  return new Promise(done => { const id = ++next; calls.set(id, done); worker.postMessage({ t: 'call', id, method, path, body: body === undefined ? undefined : JSON.stringify(body) }) })
}
// For the automatic tests of the phone build.
if (PHONE) Object.assign(window, { joaseCall: phoneCall })
