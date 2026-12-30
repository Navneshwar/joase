import { invoke, isTauri } from '@tauri-apps/api/core'
import { PHONE, phoneCall } from './phone/host'

export type Move = 'block' | 'think' | 'point' | 'slash' | 'combo' | 'cheer'
export type Status = 'new' | 'tried' | 'solved' | 'due'
export interface ProblemRow { id: string; title: string; scene: string | null; topic: string | null; method: string | null; asked: string | null; lists: string[]; lang: 'python' | 'sql'; difficulty: string; solved: boolean; status: Status }
export type Track = 'python' | 'sql'
export interface MistakeType { id: string; title: string; langs: Track[] }
export interface TopicRow { id: string; title: string; track: Track; available: boolean; solved: number; total: number; need: number; gold: boolean }
export interface Settings { knight: 'milanese' | 'gothic' | 'traveller' | 'toy'; knight_size: 'small' | 'large' | 'hidden'; reduced_motion: boolean; quality: 'low' | 'high'; ai: boolean; goal: number; roast: 'kind' | 'cheeky' | 'savage'; exam: string; focus: string; code_size: number }
export interface AiStatus { status: 'ready' | 'no_ollama' | 'no_model' | 'off'; chat_model: string; embed_model: string }
export interface State { topics: TopicRow[]; due: ProblemRow[]; today: { solved: number; streak: number }; next: Partial<Record<Track, ProblemRow & { begun: boolean }>>; current_topic: string; reminder: string | null; settings: Settings; ai: AiStatus }
export interface Demo { code: string; function: string; args: unknown[]; kinds?: (string | null)[]; tables?: Table[] }
export interface Table { name: string; columns: [string, string][]; note?: string }
export type Data = Record<string, unknown[][]>
export interface Topic { id: string; title: string; lesson: { heading: string; body: string }[]; demo: Demo; problems: ProblemRow[] }
export interface Hint { step: number; text: string }
export interface Problem extends ProblemRow {
  statement: string; examples: { input: unknown[]; output: unknown; why: string }[]; function: string; params: string[]; constraints: string[]
  link: { title: string; url: string } | null; hint_steps: number; starter: string; code: string; hints: Hint[]; checklist: string[]; solution_open: boolean
  tables: Table[] | null; columns: string[] | null; kinds: (string | null)[] | null; network: { input: string; one_way: boolean } | null
  method_title: string | null; time: string | null; space: string | null; solution: string | null; remark: string
  /** A review that is due begins empty. interview: this question belongs to the interview that is running. */
  again: boolean; interview: { id: number; ends: string } | null
}
export interface Failure { kind: 'wrong_answer' | 'error' | 'timeout' | 'memory' | 'output'; input: unknown[]; expected: unknown; actual: unknown; error: string | null; line: number | null; columns?: string[] }
export interface RunResult {
  attempt_id: number | null; passed: boolean; tests_passed: number; tests_total: number; failure: Failure | null; stdout: string; ms: number
  move: Move; label: { type: string; title: string; count: number } | null; beaten: string[]; gold: boolean
  /** Working time until the first solve. Empty once the question was solved before. */
  seconds: number | null
}
/** Long lists are cut after 100 values, and size then holds their real length. */
export interface Value { t: 'list' | 'stack' | 'scalar' | 'other'; v: string[] | string; size?: number; grid?: string[][]; pairs?: [string, string][]; bag?: string[]; ordered?: boolean }
/** Linked nodes: [number, text, next] in a list, [number, text, left, right] in a tree. */
export interface Shape { boxes: [number, string, ...(number | null)[]][]; marks: Record<string, string[]> }
export interface Stage { title: string; sql: string; columns: string[]; rows: unknown[][]; total: number }
export interface Step { line: number; vars: Record<string, Value>; pointers: { name: string; list: string; index: number }[]; shape?: number | null; calls?: string[] }
export interface Trace { steps: Step[]; shapes?: Shape[]; stages?: Stage[]; code?: string | null; result: Value | null; error: string | null; truncated: boolean }
export interface MethodRow { id: string; title: string; idea: string; total: number; solved: number }
export interface StudyList { id: string; title: string; track: Track }
export interface Shelf { id: string; title: string; track: Track; methods: MethodRow[] }
export interface Method { id: string; title: string; topic: string; topic_title: string; track: Track; time: string | null; space: string | null; idea: string; signs: string[]; steps: string[]; traps: string[]; demo: Demo; problems: ProblemRow[] }
export interface InterviewRun { code: string | null; rival: (number | null)[] | null; verdict: 'won' | 'lost' | 'draw' | null; test: number | null; track: Track | null; id: number; at: string; ends: string; minutes: number; finished: boolean; solved: number; problems: (ProblemRow & { tries: number; minute: number | null; code: string | null })[] }
/** level: how often in a row the card was known, null if it was never seen. */
export interface Theory { id: string; subject: string; q: string; a: string; level: number | null }
export interface ToolRow { id: string; title: string; track: Track; group: string; when: string; done: boolean }
export interface Tool extends ToolRow { what: string; before: string; after: string; trap: string; demo: Demo; problems: ProblemRow[] }
export interface HelpPage { id: string; title: string; group: string; words: string[]; body: string }
export interface OwnForm { kind: Track; title: string; link: string; statement: string; code: string; tests: string; tables: string; answer: string; any_order: boolean }
export interface Note { id: number; text: string; at: string }
export interface Overview { streak: number; today: { runs: number; solved: number }; days: Record<string, { runs: number; solved: number }>; end: string; levels: { level: string; total: number; solved: number }[]; quiz: { asked: number; right: number }; interviews: number; weak: { id: string; title: string; open: number }[] }
export interface Mistake { type: string; title: string; count: number; improving: boolean; attempts: { id: number; problem_id: string; problem: string; at: string; code: string; error: string | null; later_passed: boolean }[] }

let backend: Promise<{ port: number; token: string }> | null = null
const connect = () => backend ??= isTauri()
  ? invoke<{ port: number; token: string }>('backend').catch(e => { backend = null; throw new Error(String(e)) })
  : Promise.resolve({ port: Number(import.meta.env.VITE_JOASE_PORT), token: String(import.meta.env.VITE_JOASE_TOKEN) })

export async function api<T>(path: string, method = 'GET', body?: unknown, plain = false): Promise<T> {
  if (PHONE) {
    const { status, text } = await phoneCall(path, method, body)
    if (plain && status < 400) return text as T
    const data = text ? JSON.parse(text) : null
    if (status >= 400) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Try again.')
    return data as T
  }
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
  if (plain && response.ok) return await response.text() as T
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Try again.')
  return data as T
}
