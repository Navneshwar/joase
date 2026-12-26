import { useRef, useState } from 'react'
import { api, type State, type Trace, type Track } from '../api'
import type { Go, Say } from '../App'
import { Editor } from '../Editor'
import { Switch, TRACKS } from '../ProblemList'
import { Prose } from '../Prose'
import { pageFor } from '../python'
import { Replay } from '../Replay'
import { Rows } from '../Tables'

interface Output { output?: string; error: string | null; line?: number | null; ms?: number; stages?: Trace['stages'] }

const FIRST: Record<Track, string> = {
  python: "names = ['Ravi', 'Mia', 'Tom']\n\nfor i, name in enumerate(names, 1):\n    print(i, name)\n",
  sql: "CREATE TABLE Student (name TEXT, class TEXT, marks INT);\nINSERT INTO Student VALUES ('Ravi', 'A', 91), ('Mia', 'B', 78), ('Tom', 'A', 64);\n\nSELECT class, AVG(marks) AS average\nFROM Student\nGROUP BY class;\n",
}
const saved = (lang: Track) => localStorage.getItem(`joase.scratch.${lang}`) ?? FIRST[lang]

/** Any program or query, for example one from class: run it, watch it, have it explained. */
export function Scratch({ state, go, say, still }: { state: State; go: Go; say: Say; still: boolean }) {
  const [lang, setLang] = useState<Track>(() => localStorage.getItem('joase.scratch.lang') === 'sql' ? 'sql' : 'python'), [input, setInput] = useState(() => localStorage.getItem('joase.scratch.input') ?? '')
  const [out, setOut] = useState<Output | null>(null), [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null), [text, setText] = useState(''), [busy, setBusy] = useState(''), [version, setVersion] = useState(0)
  const code = useRef(saved(lang)), turn = useRef(0)
  const type = (t: string) => { code.current = t; localStorage.setItem(`joase.scratch.${lang}`, t) }
  const change = (l: Track) => { turn.current++; localStorage.setItem('joase.scratch.lang', l); code.current = saved(l); setLang(l); setOut(null); setTrace(null); setText(''); setBusy('') }
  const work = async (name: string, job: (current: () => boolean) => Promise<void>) => {
    if (busy) return
    const mine = ++turn.current, current = () => mine === turn.current
    setBusy(name)
    try { await job(current) } catch (e) { if (current()) say(null, (e as Error).message) } finally { if (current()) setBusy('') }
  }
  const body = () => ({ code: code.current, input, lang })
  const run = () => work('run', async current => { const r = await api<Output>('/scratch', 'POST', body()); if (!current()) return; setTrace(null); setOut(r); say(r.error ? 'block' : 'slash', r.error ? 'It stopped. Read the last line first.' : 'It runs.') })
  const watch = () => work('watch', async current => { const r = await api<Trace>('/scratch/watch', 'POST', body()); if (!current()) return; setOut(null); setTrace(r); say('point', 'Go step by step and say what changes.') })
  const explain = () => work('explain', async current => { say('think', 'Let me read it.'); const r = await api<{ text: string; ai: boolean }>('/scratch/explain', 'POST', body()); if (!current()) return; setText(r.text); say('point', r.ai ? 'This is how I understand it. Watch it run to check me.' : r.text) })
  const clear = () => { type(''); setVersion(v => v + 1); setOut(null); setTrace(null); setText('') }
  const page = out?.error ? pageFor(out.error) : null, last = out?.stages?.at(-1)
  return (
    <div className="lesson pad">
      <article>
        <h1>Scratchpad</h1>
        <p>Type or paste any code, for example from class. It is not tested and does not count. JOASE keeps it for you.</p>
        <div className="row"><Switch label="Language" value={lang} options={TRACKS} onChange={change} /></div>
        <Editor key={`${lang}${version}`} code={code.current} lang={lang} label={`Your ${lang === 'sql' ? 'SQL' : 'Python'} code. Press Escape, then Tab, to leave the editor.`} onChange={type} onRun={run} onSubmit={run} line={trace ? line : out?.line ?? null} bad={!trace} />
        {lang === 'python' && <label className="feed">What you type for input(), one line each<textarea rows={2} spellCheck={false} value={input} onChange={e => { setInput(e.target.value); localStorage.setItem('joase.scratch.input', e.target.value) }} /></label>}
        <div className="row"><button className="main" disabled={!!busy} title="Ctrl + Enter" onClick={run}>Run</button><button disabled={!!busy} onClick={watch}>Watch it step by step</button>{state.ai.status === 'ready' && <button disabled={!!busy} onClick={explain}>{busy === 'explain' ? 'Reading' : 'Explain it'}</button>}<button className="plain" onClick={clear}>Clear</button></div>
      </article>
      <aside>
        {trace && <><h2>Step by step</h2><Replay trace={trace} still={still} quality={state.settings.quality} onLine={setLine} /></>}
        {out && <div role="status"><h2>{lang === 'sql' ? 'Result' : 'Output'}</h2>
          {lang === 'sql' ? last && !out.error && <Rows columns={last.columns} rows={last.rows} total={last.total} /> : out.output ? <pre><code>{out.output}</code></pre> : !out.error && <p className="soft">It printed nothing.</p>}
          {out.error && <p className="wrong"><code>{out.error}</code>{out.line && ` on line ${out.line}`}</p>}
          {page && <button className="plain" onClick={() => go({ screen: 'help', page })}>What does this error mean?</button>}
          {out.ms !== undefined && <p className="soft">{Math.round(out.ms)} ms, with the start of Python.</p>}
        </div>}
        {text && <div><h2>Explained by the AI</h2><p className="soft">It can be wrong.</p><Prose text={text} /></div>}
        {!trace && !out && !text && <p className="soft">The output, the replay and the explanation appear here.</p>}
      </aside>
    </div>
  )
}
