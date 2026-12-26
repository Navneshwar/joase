// Checks the phone engine in Node: starts it, times it, and runs every reference solution through the learner's worker.
// Usage: node try.mjs <pyodide folder> <folder of the zips> [part] [parts]
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
const [dir, zip, part = '0', parts = '1'] = process.argv.slice(2)
const { loadPyodide } = await import(pathToFileURL(join(dir, 'pyodide.mjs')).href)
const t0 = Date.now(), lap = name => console.log(name, Date.now() - t0, 'ms')
const load = async () => { const py = await loadPyodide({ indexURL: dir }); for (const name of ['engine.zip', 'content.zip']) py.unpackArchive(new Uint8Array(readFileSync(join(zip, name))), 'zip', { extractDir: '/joase' }); return py }
const learn = await load(); lap('python')
learn.runPython(`import sys; sys.path[:0] = ['/joase/site']; from joase_api.phone import deepen, learner; deepen(); import importlib; sys.path[:0] = ['/joase/site/joase_api']; worker = importlib.import_module('worker')`)
let printed = '', files = {}, now = ''
learn.setStdout({ write: b => { printed += new TextDecoder().decode(b); return b.length } }); learn.setStderr({ write: b => b.length })
const learner = learn.globals.get('learner'), worker = learn.globals.get('worker')
const run = text => { printed = ''; files = {}; const at = Date.now(); try { learner(worker, text, (n, t) => { files[n] = t }) } catch (e) { console.log('DEEP', now, String(e).slice(0, 60)); process.exit(1) } return JSON.stringify({ output: printed, issue: null, ms: Date.now() - at, files }) }
const py = await load()
py.runPython(`import sys; sys.path[:0] = ['/joase/site']`)
const phone = py.pyimport('joase_api.phone'); lap('imported')
py.FS.mkdirTree('/data')
phone.begin('/data', '/joase/content', async () => { throw new Error('no model') }, run); lap('ready')
const call = async (m, p, b) => { const at = Date.now(), r = (await phone.call(m, p, b === undefined ? undefined : JSON.stringify(b))).toJs(); if (r[0] !== 200) throw new Error(`${m} ${p} ${r[0]} ${r[1].slice(0, 300)}`); return [JSON.parse(r[1]), Date.now() - at] }
if (part === '0') for (const p of ['/state', '/today', '/library', '/problems', '/help', '/cards', '/journal', '/report', '/progress', '/tests', '/training', '/tools', '/theory', '/roast', '/ai-status', '/export', '/own', '/notes']) try { console.log(p, (await call('GET', p))[1], 'ms') } catch (e) { console.log(String(e).slice(0, 120)) }
const known = JSON.parse(py.runPython(`import json; json.dumps([[k, v['solution']] for k, v in __import__('joase_api.phone').phone.app.state.catalog.problems.items()])`))
let bad = 0, slow = []
for (const [i, [id, solution]] of known.entries()) {
  if (i % Number(parts) !== Number(part)) continue
  now = id
  const [r] = await call('POST', `/problems/${id}/run`, { code: solution, mode: 'submit', seconds: 0 }).catch(e => [{ passed: false, failure: String(e) }])
  if (!r.passed) { bad++; console.log('FAILED', id, JSON.stringify(r.failure).slice(0, 300)) }
  if (r.ms > 2500) slow.push(`${id} ${r.ms}`)
}
console.log('checked', known.length, 'failed', bad, 'slow', slow.join(', ')); lap('done')
process.exit(0)
