/** The backend of JOASE in a worker: Python (Pyodide), all questions, and the learner's database, kept in IndexedDB. */
interface Py { FS: { mkdirTree(p: string): void; mount(t: unknown, o: object, p: string): void; syncfs(load: boolean, done: (e: unknown) => void): void; filesystems: { IDBFS: unknown }; readdir(p: string): string[]; stat(p: string): { mtime: Date; size: number } }; unpackArchive(b: ArrayBuffer, f: string, o: object): void; runPython(c: string): unknown; pyimport(n: string): Phone }
interface Phone { begin(data: string, content: string, ask: unknown, run: unknown): void; call(method: string, path: string, body?: string): Promise<{ toJs(): [number, string]; destroy(): void }> }

const DATA = '/data'
const asked = new Map<number, { resolve: (t: string) => void; reject: (e: Error) => void }>()
let py: Py, phone: Phone, base = '', next = 0, saving: Promise<void> = Promise.resolve(), stamp = ''

const sync = (load: boolean) => new Promise<void>((done, fail) => py.FS.syncfs(load, e => e ? fail(new Error('The phone could not save. Is its storage full?')) : done()))
const look = () => py.FS.readdir(DATA).filter(n => n.length > 2).map(n => { const s = py.FS.stat(`${DATA}/${n}`); return `${n}${+s.mtime}${s.size}` }).join()
/** An answer leaves only after its changes are really stored. */
async function keep() {
  if (look() === stamp) return saving
  return saving = saving.catch(() => {}).then(async () => { const now = look(); if (now !== stamp) { await sync(false); stamp = now } })
}
const ask = (path: string, body: string) => new Promise<string>((resolve, reject) => { const id = ++next; asked.set(id, { resolve, reject }); postMessage({ t: 'ask', id, path, body }) })
/** Runs learner code in the other worker and waits. The service worker holds this request open until the run is over. */
function run(payload: string, seconds: number) {
  const id = `${Date.now()}-${++next}`, wait = new XMLHttpRequest()
  postMessage({ t: 'run', id, payload, seconds })
  wait.open('GET', `${base}__wait/${id}`, false)
  wait.send()
  if (wait.status !== 200) throw new Error('The run gave no answer.')
  return wait.responseText
}

async function start(from: string) {
  base = from
  const part = (name: string) => fetch(`${base}py/${name}`).then(r => { if (!r.ok) throw new Error('A part of JOASE is missing. Install it again.'); return r.arrayBuffer() })
  const [{ loadPyodide }, code, content] = await Promise.all([import(/* @vite-ignore */ `${base}py/pyodide.mjs`), part('engine.zip'), part('content.zip')])
  py = await loadPyodide({ indexURL: `${base}py/` })
  for (const zip of [code, content]) py.unpackArchive(zip, 'zip', { extractDir: '/joase' })
  py.FS.mkdirTree(DATA)
  py.FS.mount(py.FS.filesystems.IDBFS, {}, DATA)
  await sync(true)
  stamp = look()
  py.runPython(`import sys; sys.path.insert(0, '/joase/site')`)
  phone = py.pyimport('joase_api.phone')
  phone.begin(DATA, '/joase/content', ask, run)
  await keep()
}

addEventListener('message', async ({ data: m }) => {
  if (m.t === 'start') return start(m.base).then(() => postMessage({ t: 'ready' }), e => postMessage({ t: 'broken', text: String(e?.message ?? e).slice(-400) }))
  if (m.t === 'answer') { const a = asked.get(m.id); asked.delete(m.id); return m.error ? a?.reject(new Error(m.error)) : a?.resolve(m.text) }
  if (m.t !== 'call') return
  try {
    const answer = await phone.call(m.method, m.path, m.body), [status, text] = answer.toJs()
    answer.destroy()
    await keep()
    postMessage({ t: 'done', id: m.id, status, text })
    // Work that goes on after the answer can change the data too.
    setTimeout(() => keep().catch(() => {}), 3000)
  } catch (e) { postMessage({ t: 'done', id: m.id, status: 500, text: JSON.stringify({ detail: String((e as Error).message ?? e).split('\n').filter(Boolean).at(-1) }) }) }
})
export {}
