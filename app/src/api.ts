import { invoke, isTauri } from '@tauri-apps/api/core'

export type Move = 'block' | 'think' | 'point' | 'slash' | 'combo' | 'cheer'
export type Status = 'new' | 'tried' | 'solved' | 'due'
export interface ProblemRow { id: string; title: string; topic: string | null; difficulty: string; status: Status }
export interface TopicRow { id: string; title: string; available: boolean; solved: number; total: number; gold: boolean }
export interface Settings { knight: 'milanese' | 'gothic' | 'traveller' | 'toy'; knight_size: 'small' | 'large' | 'hidden'; reduced_motion: boolean; quality: 'low' | 'high'; ai: boolean }
export interface AiStatus { status: 'ready' | 'no_ollama' | 'no_model' | 'off'; chat_model: string; embed_model: string }
export interface State { topics: TopicRow[]; due: ProblemRow[]; current_topic: string; reminder: string | null; settings: Settings; ai: AiStatus }
export interface Demo { code: string; function: string; args: unknown[]; kinds?: (string | null)[] }
export interface Topic { id: string; title: string; lesson: { heading: string; body: string }[]; demo: Demo; problems: ProblemRow[] }
export interface Hint { step: number; text: string }
export interface Problem extends ProblemRow {
  statement: string; examples: { input: unknown[]; output: unknown; why: string }[]; function: string; params: string[]; constraints: string[]
  link: { title: string; url: string } | null; hint_steps: number; starter: string; code: string; hints: Hint[]; checklist: string[]; solution_open: boolean
}
export interface Failure { kind: 'wrong_answer' | 'error' | 'timeout' | 'memory' | 'output'; input: unknown[]; expected: unknown; actual: unknown; error: string | null; line: number | null }
export interface RunResult {
  attempt_id: number | null; passed: boolean; tests_passed: number; tests_total: number; failure: Failure | null; stdout: string; ms: number
  move: Move; label: { type: string; title: string; count: number } | null; beaten: string[]; gold: boolean
}
export interface Value { t: 'list' | 'stack' | 'scalar' | 'other'; v: string[] | string }
export interface Step { line: number; vars: Record<string, Value>; pointers: { name: string; list: string; index: number }[] }
export interface Trace { steps: Step[]; result: Value | null; error: string | null; truncated: boolean }
export interface Mistake { type: string; title: string; count: number; improving: boolean; attempts: { id: number; problem_id: string; problem: string; at: string; code: string; error: string | null; later_passed: boolean }[] }

let backend: Promise<{ port: number; token: string }> | null = null
const connect = () => backend ??= isTauri()
  ? invoke<{ port: number; token: string }>('backend').catch(e => { backend = null; throw new Error(String(e)) })
  : Promise.resolve({ port: Number(import.meta.env.VITE_JOASE_PORT), token: String(import.meta.env.VITE_JOASE_TOKEN) })

export async function api<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const { port, token } = await connect()
  let response: Response
  try {
    response = await fetch(`http://127.0.0.1:${port}/api${path}`, {
      method,
      headers: { 'X-Joase-Token': token, ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new Error('JOASE lost contact with its Python engine. Close the app and open it again.')
  }
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Try again.')
  return data as T
}
