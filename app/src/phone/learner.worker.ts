/** Runs the learner's code, and code the AI wrote. It has Python and nothing else: no network, no storage, no part of the app. */
const CAP = 65536, HEAP = 400 * 1024 * 1024
/** What code in this worker could use to reach the internet or the saved data. */
const AWAY = ['fetch', 'XMLHttpRequest', 'WebSocket', 'WebSocketStream', 'WebTransport', 'EventSource', 'indexedDB', 'caches', 'BroadcastChannel', 'SharedWorker', 'Worker', 'importScripts', 'Notification', 'navigator', 'FileReaderSync', 'RTCPeerConnection']

async function start(base: string) {
  const { loadPyodide } = await import(/* @vite-ignore */ `${base}py/pyodide.mjs`)
  const zip = await fetch(`${base}py/engine.zip`).then(r => r.arrayBuffer())
  const py = await loadPyodide({ indexURL: `${base}py/` })
  py.unpackArchive(zip, 'zip', { extractDir: '/joase' })
  py.runPython(`
import sys, importlib
sys.path[:0] = ['/joase/site/joase_api', '/joase/site']
worker = importlib.import_module('worker')
from joase_api.phone import deepen, learner
deepen()
import random, re, string, dataclasses, enum, operator, decimal, fractions, statistics, datetime
`)
  const learner = py.globals.get('learner'), worker = py.globals.get('worker')
  let printed = 0, words = ''
  const text = new TextDecoder(), flush = () => { if (words) postMessage({ t: 'out', text: words }); words = '' }
  const write = (b: Uint8Array) => {
    printed += b.length
    if (printed > CAP) { flush(); postMessage({ t: 'flood' }); throw new Error('It printed too much.') }
    words += text.decode(b.slice(), { stream: true })
    return b.length
  }
  py.setStdout({ write }); py.setStderr({ write })
  for (let o: object | null = self; o && o !== Object.prototype; o = Object.getPrototypeOf(o)) for (const name of AWAY) delete (o as Record<string, unknown>)[name]
  for (const name of AWAY) Object.defineProperty(self, name, { value: undefined, configurable: false, writable: false })
  addEventListener('message', ({ data: m }) => {
    if (m.t !== 'run') return
    printed = 0; words = ''
    const at = performance.now()
    let broken = false, deep = false
    try { learner(worker, m.payload, (name: string, content: string) => { flush(); postMessage({ t: 'file', name, text: content }) }) } catch (e) { broken = true; deep = String(e).includes('call stack') }
    flush()
    postMessage({ t: 'end', deep, ms: Math.round(performance.now() - at), stale: broken || py._module.HEAPU8.length > HEAP })
  })
}
addEventListener('message', ({ data: m }) => { if (m.t === 'start') start(m.base).then(() => postMessage({ t: 'ready' }), e => postMessage({ t: 'broken', text: String(e) })) })
export {}
