import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, type Note, type OwnForm, type ProblemRow, type State } from '../api'
import type { Go, Say } from '../App'
import { PHONE } from '../phone/host'
import { Switch, TRACKS, WORD } from '../ProblemList'

const EMPTY: OwnForm = { kind: 'python', title: '', link: '', statement: '', code: '', tests: '', tables: '', answer: '', any_order: false }

interface Open { start: OwnForm; id?: string; note?: Note; warnings: string[]; turn?: number }
/** A half-finished form survives a look at another page. */
const kept = (): Open | null => { try { return JSON.parse(localStorage.getItem('joase.form') ?? 'null') } catch { return null } }

interface Made { form: OwnForm; warnings: string[]; ai: boolean }

export function Own({ state, note = false, go, say }: { state: State; note?: boolean; go: Go; say: Say }) {
  const [rows, setRows] = useState<ProblemRow[] | null>(null), [sure, setSure] = useState('')
  // The form is open for a new problem, for a saved one, or for a note that became a question.
  const [form, setForm] = useState<Open | null>(() => note ? null : kept()), waiting = form ? null : kept()
  const load = () => api<ProblemRow[]>('/own').then(setRows).catch(e => say(null, e.message))
  useEffect(() => { load() }, [])
  const remove = (id: string) => sure === id ? api(`/own/${id}`, 'DELETE').then(() => { if (kept()?.id === id) localStorage.removeItem('joase.form'); setSure(''); load() }).catch(e => say(null, e.message)) : setSure(id)
  const change = (id: string) => api<OwnForm>(`/own/${id}`).then(start => setForm({ start, id, warnings: [] })).catch(e => say(null, e.message))
  if (form) return <Form key={form.turn ?? 0} {...form} go={go} say={say} close={() => { localStorage.removeItem('joase.form'); setForm(null); load() }} again={m => setForm(f => f && { ...f, start: { ...EMPTY, ...m.form }, warnings: m.warnings, turn: (f.turn ?? 0) + 1 })} />
  return (
    <div className="page">
      <h1>My problems</h1>
      <p>Bring a problem from anywhere. JOASE tests your code, replays it and remembers your mistakes, just like with the built-in ones.</p>
      <div><button onClick={() => go({ screen: 'scratch' })}>Open the scratchpad</button> <span className="soft">Run, watch and understand any code from class.</span></div>
      <Notes state={state} focus={note} say={say} chosen={(note, m) => setForm({ start: { ...EMPTY, ...m.form }, note, warnings: m.warnings })} />
      {waiting && <div className="row"><button onClick={() => setForm(waiting)}>Go on with {waiting.start.title ? `“${waiting.start.title}”` : 'the unfinished question'}</button></div>}
      <h2>Saved problems</h2>
      <div><button onClick={() => setForm({ start: EMPTY, warnings: [] })}>Paste a whole problem</button></div>
      {rows?.length === 0 && <p>None yet. Add the next one you get stuck on.</p>}
      <ul className="problems own-list">{rows?.map(p => (
        <li key={p.id}>
          <button onClick={() => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })}><span>{p.title}</span><small>{p.lang === 'sql' ? 'SQL' : 'Python'}</small><small className={`status ${p.status}`}>{WORD[p.status]}</small></button>
          <button onClick={() => change(p.id)} aria-label={`Change ${p.title}`}>Change</button>
          <button onClick={() => remove(p.id)} aria-label={`Delete ${p.title}`}>{sure === p.id ? 'Delete for good?' : 'Delete'}</button>
        </li>
      ))}</ul>
    </div>
  )
}

/** Fast typing in class. Every word is saved at once, and the AI writes the question later. */
function Notes({ state, focus, say, chosen }: { state: State; focus: boolean; say: Say; chosen: (note: Note, made: Made) => void }) {
  const [notes, setNotes] = useState<Note[]>([]), [text, setText] = useState(() => localStorage.getItem('joase.note') ?? ''), [busy, setBusy] = useState<number | null>(null), [sure, setSure] = useState<number | null>(null)
  const box = useRef<HTMLTextAreaElement>(null), saving = useRef(false), latest = useRef(text)
  const load = () => api<Note[]>('/notes').then(setNotes).catch(e => say(null, e.message))
  useEffect(() => { load() }, [])
  const type = (t: string) => { latest.current = t; localStorage.setItem('joase.note', t); setText(t) }
  const save = async () => {
    if (!text.trim() || saving.current) return null
    saving.current = true
    try { const n = await api<Note>('/notes', 'POST', { text })
      // What was typed while it was being saved belongs to the next note.
      type(latest.current.startsWith(text) ? latest.current.slice(text.length).trimStart() : latest.current)
      load(); box.current?.focus(); return n } catch (e) { say(null, (e as Error).message); return null } finally { saving.current = false }
  }
  const make = async (note: Note | null) => {
    if (!note || busy !== null) return
    setBusy(note.id); say('think', state.ai.status === 'ready' ? 'I am turning your notes into a question. The first time can take a minute or two.' : 'The AI is not running, so I copy your notes into the form.')
    try { const m = await api<Made>(`/notes/${note.id}/draft`, 'POST', {}); say('point', m.ai ? 'Read it through and change what is wrong. Check the examples most of all.' : m.warnings[0]); chosen(note, m) } catch (e) { say(null, (e as Error).message); setBusy(null) }
  }
  const change = (n: Note, t: string) => { setNotes(all => all.map(x => x.id === n.id ? { ...x, text: t } : x)); api(`/notes/${n.id}`, 'PUT', { text: t }).catch(e => say(null, e.message)) }
  return (
    <section className="sheet notes">
      <h2>Quick notes</h2>
      <p>For class: type as fast as you can. Spelling does not matter. The AI turns it into a full question that you can edit.</p>
      <textarea ref={box} rows={5} autoFocus={focus} aria-label="Quick note" placeholder={'giv arr n target, find 2 nos sum = targt, retrn index, ex 4 9 6 20 t 10 ans 0 2'} value={text} onChange={e => type(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); save() } }} />
      <div className="row"><button className="main" disabled={!text.trim() || busy !== null} onClick={async () => make(await save())}>Make a question</button><button disabled={!text.trim()} onClick={save}>Save and write the next one</button><span className="soft">{PHONE ? 'The microphone on your keyboard types what you say.' : 'Ctrl + Enter saves. Alt + N brings you here from any page. Windows + H types what you say, if you are online.'}</span></div>
      {notes.length > 0 && <ul className="note-list">{notes.map(n => (
        <li key={n.id}><textarea rows={Math.min(6, n.text.split('\n').length + 1)} aria-label={`Note from ${n.at}`} defaultValue={n.text} onBlur={e => { if (e.target.value !== n.text) change(n, e.target.value) }} />
          <div className="row"><button disabled={busy !== null} onClick={() => make(n)}>{busy === n.id ? 'Writing the question' : 'Make a question'}</button><button className="plain" onClick={() => sure === n.id ? api(`/notes/${n.id}`, 'DELETE').then(() => { setSure(null); load() }).catch(e => say(null, e.message)) : setSure(n.id)}>{sure === n.id ? 'Delete for good?' : 'Delete'}</button></div></li>
      ))}</ul>}
    </section>
  )
}

function Form({ start, id, note, warnings, go, say, close, again }: { start: OwnForm; id?: string; note?: Note; warnings: string[]; go: Go; say: Say; close: () => void; again: (made: Made) => void }) {
  const [writing, setWriting] = useState(false)
  const rewrite = async () => {
    if (!note || writing) return
    setWriting(true); say('think', 'I will try to understand it differently.')
    try { const m = await api<Made>(`/notes/${note.id}/draft`, 'POST', { kind: form.kind, again: true }); say('point', 'Here is another version.'); again(m) } catch (e) { say(null, (e as Error).message); setWriting(false) }
  }
  const [form, setForm] = useState(start), [error, setError] = useState(''), [busy, setBusy] = useState(false)
  const set = (part: Partial<OwnForm>) => setForm(f => ({ ...f, ...part })), sql = form.kind === 'sql'
  useEffect(() => { if (note || id || JSON.stringify(form) !== JSON.stringify(EMPTY)) localStorage.setItem('joase.form', JSON.stringify({ start: form, id, note, warnings })) }, [form])
  const save = async (e: FormEvent) => {
    e.preventDefault()
    if (busy) return
    setBusy(true); setError('')
    try {
      const saved = await api<{ id: string }>(id ? `/own/${id}` : '/own', id ? 'PUT' : 'POST', form)
      // The note may have been changed while the AI was writing. Then the newer words must stay.
      if (note) await api<Note[]>('/notes').then(all => all.some(n => n.id === note.id && n.text === note.text) && api(`/notes/${note.id}`, 'DELETE')).catch(() => {})
      localStorage.removeItem('joase.form')
      go({ screen: 'solve', problem: saved.id, review: false })
    } catch (x) { setError((x as Error).message); setBusy(false) }
  }
  return (
    <div className="page">
      <h1>{id ? 'Change this problem' : note ? 'Your question' : 'Add a problem'}</h1>
      {warnings.length > 0 && <ul className="warnings" role="status">{warnings.map(w => <li key={w}>{w}</li>)}</ul>}
      {note && <details open><summary>What you typed</summary><pre>{note.text}</pre><button onClick={rewrite} disabled={writing}>{writing ? 'Writing it again' : `Write it again as ${sql ? 'SQL' : 'Python'}`}</button></details>}
      <form className="add" onSubmit={save}>
        <Switch label="Language" value={form.kind} options={TRACKS} onChange={kind => set({ kind })} />
        <label>Title {!sql && <small>Optional if the question below has one</small>}<input maxLength={120} required={sql} value={form.title} onChange={e => set({ title: e.target.value })} /></label>
        <label>The question {!sql && <small>You can paste a whole question from a website or a worksheet, from its title to the constraints. JOASE turns the examples into tests.</small>}
          <textarea className="words" required rows={sql ? 6 : 12} maxLength={40000} placeholder={sql ? 'Which guests have never ordered a meal? Return their names.' : 'What the question asks\n\nExample 1:\nInput: nums = [4,6], target = 10\nOutput: [0,1]\n\nConstraints:\n2 <= nums.length'} value={form.statement} onChange={e => set({ statement: e.target.value })} /></label>
        {sql ? <>
          <label>The tables with some rows <small>JOASE makes more tests by leaving rows out.</small>
            <textarea required rows={8} spellCheck={false} placeholder={"CREATE TABLE Guest (id INT, name TEXT);\nINSERT INTO Guest VALUES (1, 'Ann'), (2, 'Bo');"} value={form.tables} onChange={e => set({ tables: e.target.value })} /></label>
          <details open={!start.answer}><summary>{start.answer ? 'Show or change the model answer' : 'The model answer'}</summary>
            <label>A query that gives the right answer <small>Your own query is compared with it. In the question it stays hidden until you open the solution.</small>
              <textarea rows={5} spellCheck={false} placeholder="SELECT name FROM Guest WHERE ..." value={form.answer} onChange={e => set({ answer: e.target.value })} /></label></details>
          <label className="check"><input type="checkbox" checked={form.any_order} onChange={e => set({ any_order: e.target.checked })} />The order of the rows does not matter, unless the query has ORDER BY</label>
        </> : <>
          <label>The Python code it starts with <small>The function with its inputs, or the class with its methods</small>
            <textarea required rows={3} spellCheck={false} placeholder={'class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:'} value={form.code} onChange={e => set({ code: e.target.value })} /></label>
          <label>More tests, one per line <small>Optional, but two examples miss many mistakes. Add small and tricky cases, such as an empty list.</small>
            <textarea rows={3} spellCheck={false} placeholder={'twoSum([3, 3], 6) == [0, 1]'} value={form.tests} onChange={e => set({ tests: e.target.value })} /></label>
          <label className="check"><input type="checkbox" checked={form.any_order} onChange={e => set({ any_order: e.target.checked })} />The answer is a list, and its order does not matter</label>
        </>}
        <label>Link to the original <small>Optional</small><input type="url" placeholder="https://" value={form.link} onChange={e => set({ link: e.target.value })} /></label>
        {error && <p className="wrong" role="alert">{error}</p>}
        <div className="row"><button className="main" disabled={busy}>{id ? 'Save and solve' : 'Add and solve'}</button><button type="button" onClick={close}>Cancel</button></div>
        {!sql && <p className="soft">Works with numbers, text, lists, linked lists and binary trees. It also takes questions that ask you to design a class, such as a stack or a cache: paste the class it starts with.</p>}
      </form>
    </div>
  )
}
