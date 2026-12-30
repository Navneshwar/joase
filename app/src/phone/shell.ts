/** The AI on the phone. The Android shell runs llama.cpp and this file translates between it and the backend, which speaks Ollama. */
export interface ModelState { state: 'none' | 'loading' | 'checking' | 'ready' | 'broken'; done: number; total: number; name: string; free: number; note: string }
interface Shell {
  model(): string
  fetchModel(): void
  dropModel(): void
  ask(id: number, body: string): void
  save(name: string, type: string, text: string): void
  open(url: string): void
  speak(text: string): void
  hush(): void
  color(back: string, bar: string): void
  update(): void
  updateState(): string
}
declare global { interface Window { JoaseShell?: Shell; joaseAnswer?: (id: number, ok: boolean, text: string) => void } }

export const shell = window.JoaseShell
const open = new Map<number, { done: (t: string) => void; fail: (e: Error) => void }>()
let next = 0
window.joaseAnswer = (id, ok, text) => { const p = open.get(id); open.delete(id); if (ok) p?.done(text); else p?.fail(new Error(text)) }

export const modelState = (): ModelState | null => shell ? JSON.parse(shell.model()) : null

interface Chat { messages: unknown[]; format?: object; options?: { num_predict?: number; temperature?: number } }

export async function answer(path: string, body: string): Promise<string> {
  const now = modelState()
  if (!shell || !now || now.state !== 'ready') { if (path === '/api/tags' && shell) return '{"models":[]}'; throw new Error('no model') }
  // One model does everything here, so it goes by both names the backend knows.
  if (path === '/api/tags' || path === '/api/ps') return JSON.stringify({ models: ['qwen2.5-coder:3b', 'embeddinggemma'].map(name => ({ name })) })
  if (path !== '/api/chat') throw new Error('not on a phone')
  const ask = JSON.parse(body) as Chat
  if (!ask.messages.length) return '{}'
  const id = ++next
  const text = await new Promise<string>((done, fail) => {
    open.set(id, { done, fail })
    shell!.ask(id, JSON.stringify({ messages: ask.messages, // A small model can ramble until it is cut off, and on a phone that takes minutes.
      max_tokens: Math.min(ask.options?.num_predict ?? 400, 700), ...(ask.options?.temperature !== undefined ? { temperature: ask.options.temperature } : {}), ...(ask.format ? { response_format: { type: 'json_schema', json_schema: { name: 'answer', schema: ask.format } } } : {}) }))
  })
  return JSON.stringify({ message: { content: JSON.parse(text).choices[0].message.content } })
}
