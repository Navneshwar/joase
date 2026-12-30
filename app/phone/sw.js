// Two jobs: hold the Python worker's request open while learner code runs, and keep the web version working offline.
const VERSION = '__VERSION__', FILES = [/*FILES*/]
const waiting = new Map(), early = new Map()
// The same rules for every file, so also for the workers.
const RULES = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'self'; img-src 'self' data: blob:; font-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-src 'none'"

// The browser itself looks for a new version of this file. While this mark exists, a new version is refused: only the button in Settings takes it away.
const BUTTON = 'update-only-by-button'

async function install() {
  if (!FILES.length) return skipWaiting()
  if (registration.active && await caches.has(BUTTON)) throw new Error('A new version waits for the button in Settings.')
  await (await caches.open(VERSION)).addAll(FILES)
  await skipWaiting()
}
addEventListener('install', e => e.waitUntil(install()))
addEventListener('activate', e => e.waitUntil(Promise.all([clients.claim(), caches.keys().then(names => Promise.all(names.filter(n => n !== VERSION && n !== BUTTON).map(n => caches.delete(n))))])))
addEventListener('message', ({ data: { id, text } }) => { const done = waiting.get(id); if (done) { waiting.delete(id); done(text) } else early.set(id, text) })
addEventListener('fetch', e => {
  const url = new URL(e.request.url)
  if (url.origin !== location.origin) return
  const id = url.pathname.split('/__wait/')[1]
  if (id) {
    const text = early.has(id) ? Promise.resolve(early.get(id)) : new Promise(done => waiting.set(id, done))
    early.delete(id)
    return e.respondWith(text.then(t => new Response(t, { headers: { 'Content-Type': 'text/plain;charset=utf-8', 'Cache-Control': 'no-store' } })))
  }
  if (!FILES.length || e.request.method !== 'GET') return
  e.respondWith(caches.open(VERSION).then(c => c.match(e.request, { ignoreSearch: true })).then(found => found ?? fetch(e.request)).then(r => {
    if (!r.ok || r.type === 'opaque') return r
    const headers = new Headers(r.headers)
    headers.set('Content-Security-Policy', RULES)
    return new Response(r.body, { status: r.status, headers })
  }))
})
