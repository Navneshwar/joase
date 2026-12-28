import { execFileSync, spawn } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { PORT, TOKEN } from '../playwright.config.ts'

const root = join(import.meta.dirname, '../..'), python = join(root, 'backend/.venv/Scripts/python.exe')
// Set before the start: no AI, so that a test never starts the Ollama of this PC, and little 3D, which is slow without a graphics card.
const CALM = `import sys
from joase_api.db import Store
with Store(sys.argv[1]).connect() as db: db.executemany("UPDATE settings SET value=? WHERE key=?", [('false','ai'),('true','reduced_motion'),('"low"','quality'),('"hidden"','knight_size')])`

/** Starts the real backend with an empty data folder of its own. */
export default async function start() {
  const data = mkdtempSync(join(tmpdir(), 'joase-test-')), cwd = join(root, 'backend')
  execFileSync(python, ['-c', CALM, data], { cwd })
  // It stops when its input closes, so the input must stay open.
  const backend = spawn(python, ['-m', 'joase_api', '--port', String(PORT), '--data', data, '--content', join(root, 'content')], { cwd, env: { ...process.env, JOASE_TOKEN: TOKEN }, stdio: ['pipe', 'pipe', 'inherit'] })
  const ended = new Promise<void>(done => backend.once('exit', () => done()))
  await new Promise<void>((done, fail) => {
    backend.stdout.on('data', text => { if (String(text).includes('JOASE_READY')) done() })
    backend.once('exit', code => fail(new Error(`The backend stopped with code ${code}.`)))
  })
  return async () => {
    backend.stdin.end()
    await ended
    rmSync(data, { recursive: true, force: true, maxRetries: 5 })
  }
}
