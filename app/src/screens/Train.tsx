import { useEffect, useMemo, useRef, useState, type FormEvent, type KeyboardEvent, type ReactNode } from 'react'
import { api, type Failure, type Method, type Problem, type Shelf, type Step, type Trace, type Value } from '../api'
import type { Game, Go, Say } from '../App'
import { useTrack } from '../camps'
import { Drawing } from '../Drawing'
import { Editor } from '../Editor'
import { LEVEL, Switch, TRACKS } from '../ProblemList'
import { Prose } from '../Prose'
import { brief, inputs, py } from '../python'
import { Rows, Schema } from '../Tables'
import { Cards } from './Cards'
import { Hydra } from './Hydra'

type Level = 'easy' | 'medium' | 'hard'
type Scores = Record<Exclude<Game, 'cards' | 'hydra'>, { played: number; won: number }>
interface About extends Pick<Problem, 'title' | 'asked' | 'difficulty' | 'statement' | 'examples' | 'params' | 'constraints' | 'tables' | 'columns'> { problem: string }
interface Checked { passed: boolean; tests_passed: number; tests_total: number; failure: Failure | null }
interface Props { go: Go; say: Say; id?: string }

const GAMES: [Exclude<Game, 'cards' | 'hydra'>, string, string][] = [
  ['bug', 'Break the code', 'This solution has a bug. Find an input that proves it, then repair it.'],
  ['build', 'Rebuild the solution', 'The lines of a solution fell on the floor. Put them back in order.'],
  ['computer', 'Be the computer', 'The code stops before a line. What will the variable be after it?'],
  ['cost', 'Guess the cost', 'Read the code and say how fast it is. Then see it measured.'],
]
const LEVELS = [['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']] as const
const useLevel = () => {
  const [level, set] = useState<Level>(() => { const l = localStorage.getItem('joase.level'); return l === 'medium' || l === 'hard' ? l : 'easy' })
  return [level, (l: Level) => { localStorage.setItem('joase.level', l); set(l) }] as const
}

export function Train({ game, id, go, say }: Props & { game?: Game }) {
  const [scores, setScores] = useState<Scores | null>(null)
  useEffect(() => { if (!game) api<Scores>('/training').then(setScores).catch(e => say(null, e.message)) }, [game])
  if (game === 'cards') return <div className="page train"><button className="plain" onClick={() => go({ screen: 'train' })}>All training games</button><h1>Flashcards</h1><Cards theory={id === 'theory'} go={go} say={say} /></div>
  if (game === 'hydra') return <div className="page train"><button className="plain" onClick={() => go({ screen: 'train' })}>All training games</button><h1>The mistake hydra</h1><Hydra go={go} say={say} /></div>
  if (game) {
    const Play = { bug: Bug, build: Build, computer: Computer, cost: Cost }[game]
    return <div className="page train"><button className="plain" onClick={() => go({ screen: 'train' })}>All training games</button><h1>{GAMES.find(g => g[0] === game)![1]}</h1><Play key={id} id={id} go={go} say={say} /></div>
  }
  return (
    <div className="page">
      <h1>Training games</h1>
      <p>Short games for the skills around the code: testing, reading, ordering and judging. Each one uses real interview questions.</p>
      <div><button className="main" onClick={() => go({ screen: 'train', game: GAMES[Math.floor(Math.random() * GAMES.length)][0] })}>Surprise me</button></div>
      <ul className="shelf">
        <li><button onClick={() => go({ screen: 'train', game: 'hydra' })}><strong>The mistake hydra</strong><span>A monster with five heads, made of your own most frequent mistake. Cut them off by solving.</span><small>Your personal enemy</small></button></li>
        {GAMES.map(([key, name, about]) => <li key={key}><button onClick={() => go({ screen: 'train', game: key })}><strong>{name}</strong><span>{about}</span><small>{scores?.[key].played ? `Won ${scores[key].won} of ${scores[key].played}` : 'Not played yet'}</small></button></li>)}
        <li><button onClick={() => go({ screen: 'train', game: 'cards' })}><strong>Flashcards</strong><span>Signs, costs, tools and your own mistakes. They come back just before you forget them.</span><small>A few minutes a day</small></button></li>
        <li><button onClick={() => go({ screen: 'learn', quiz: true })}><strong>Which method fits?</strong><span>Read a question and pick the method before you see any code.</span><small>A quiz</small></button></li>
      </ul>
      <p className="soft">The games can show you a question you have not solved. Once you see its solution there, it counts as solved only when you solve it again on a later day.</p>
    </div>
  )
}

const Question = ({ q, children }: { q: About; children?: ReactNode }) => (
  <section className="sheet">
    <div className="row"><h2>{q.title}</h2><span className="soft">{[LEVEL[q.difficulty], q.asked].filter(Boolean).join(', ')}</span></div>
    <Prose text={q.statement} />
    {q.tables ? <><Schema tables={q.tables} /><Rows caption="Answer" columns={q.columns ?? []} rows={q.examples[0].output as unknown[][]} /></>
      : q.examples.slice(0, 2).map((x, i) => <p key={i}><code>{inputs(q.params, x.input)}</code> gives <code>{brief(py(x.output))}</code></p>)}
    {children}
  </section>
)

/** Loads a new question. Only the answer to the newest request may change the page. */
function useQuestion<T>(path: string, say: Say, reset: () => void) {
  const [q, setQ] = useState<T | null>(null), turn = useRef(0)
  const next = (at = path) => { const mine = ++turn.current; reset(); setQ(null); api<T>(at).then(x => { if (mine === turn.current) setQ(x) }).catch(e => { if (mine === turn.current) say(null, e.message) }) }
  useEffect(() => { next(); return () => { turn.current++ } }, [path])
  return { q, next, live: () => { const mine = turn.current; return () => mine === turn.current } }
}

const Failed = ({ r, params }: { r: Checked; params: string[] }) => (
  <p>{r.tests_passed} of {r.tests_total} tests pass. {r.failure && (r.failure.error && r.failure.kind !== 'wrong_answer' ? <code>{r.failure.error}{r.failure.line ? ` (line ${r.failure.line})` : ''}</code> : params.length ? <>For <code>{inputs(params, r.failure.input)}</code> it gives <code>{brief(py(r.failure.actual))}</code>, not <code>{brief(py(r.failure.expected))}</code>.</> : 'The rows are not the expected ones.')}</p>
)

interface Broke { broken: boolean; expected: unknown; actual: unknown; error: string | null; kind: string | null }
interface Shown { solution: string; input: unknown[] | null; kind: string | null }

function Bug({ id, go, say }: Props) {
  const [level, setLevel] = useLevel(), [input, setInput] = useState(''), [tries, setTries] = useState<{ input: string; note: string }[]>([]), [won, setWon] = useState<(Broke & { input: string }) | null>(null)
  const [shown, setShown] = useState<Shown | null>(null), [fixed, setFixed] = useState<Checked | null>(null), [busy, setBusy] = useState(false), code = useRef('')
  const { q, next, live } = useQuestion<About & { name: string; code: string }>(id ? `/training/bug?problem_id=${id}` : `/training/bug?level=${level}`, say, () => { setInput(''); setTries([]); setWon(null); setShown(null); setFixed(null); setBusy(false) })
  useEffect(() => { if (q) { code.current = q.code; setInput(inputs(q.params, q.examples[0].input)); say('think', 'The examples may well pass. Think of the small, the equal and the empty.') } }, [q])
  if (!q) return <p className="soft">Hiding a bug.</p>
  const work = async (job: (current: () => boolean) => Promise<void>) => { if (busy) return; const current = live(); setBusy(true); try { await job(current) } catch (e) { if (current()) say('think', (e as Error).message) } finally { if (current()) setBusy(false) } }
  const attack = (e: FormEvent) => { e.preventDefault(); work(async current => {
    const r = await api<Broke>(`/training/bug/${q.problem}/break`, 'POST', { name: q.name, input })
    if (!current()) return
    if (r.broken) { setWon({ ...r, input }); say('slash', `Got it. The bug: ${r.kind!.toLowerCase()}. Now repair it.`) }
    else { setTries(t => [{ input, note: `gives ${brief(py(r.actual))}, which is right` }, ...t].slice(0, 6)); say('block', 'It survived that one. What does the code never check?') }
  }) }
  const repair = () => work(async current => { const r = await api<Checked>(`/training/bug/${q.problem}/fix`, 'POST', { code: code.current }); if (!current()) return; setFixed(r); say(r.passed ? 'combo' : 'block', r.passed ? 'Repaired. Every test passes.' : 'Not yet. Look at the case below.') })
  const giveUp = () => work(async current => { const r = await api<Shown>(`/training/${q.problem}/give-up`, 'POST', { game: 'bug', name: q.name, broken: !!won }); if (!current()) return; setShown(r); say('point', 'Compare the two, line by line. What differs?') })
  return (
    <>
      {!id && <div className="row"><Switch label="Level" value={level} options={LEVELS} onChange={setLevel} /></div>}
      <Question q={q}>{q.constraints.length > 0 && <p className="soft">Limits: {q.constraints.join('; ')}</p>}</Question>
      <section className="sheet">
        <h2>{won ? 'Now repair it' : 'One bug is hiding here'}</h2>
        <Editor key={`${q.problem}${q.name}${!!won}`} code={q.code} label="Code with a bug" onChange={won ? c => { code.current = c } : undefined} onSubmit={won ? repair : undefined} />
        {!won && !shown && <>
          <form className="row" onSubmit={attack}><input className="search mono" spellCheck={false} aria-label="An input that breaks it" value={input} onChange={e => setInput(e.target.value)} /><button className="main" disabled={busy}>Attack</button><button type="button" disabled={busy} onClick={giveUp}>Show me</button></form>
          {tries.length > 0 && <ul className="links">{tries.map((t, i) => <li key={tries.length - i}><code>{t.input}</code> <span className="soft">{t.note}</span></li>)}</ul>}
        </>}
        {won && <div role="status">
          <p><strong>You broke it.</strong> For <code>{won.input}</code> it {won.error ? <>stops with <code>{won.error}</code></> : <>gives <code>{brief(py(won.actual))}</code></>}. The right answer is <code>{brief(py(won.expected))}</code>.</p>
          {fixed && (fixed.passed ? <p><strong>All {fixed.tests_total} tests pass.</strong></p> : <Failed r={fixed} params={q.params} />)}
          <div className="row">{!fixed?.passed && <button className="main" disabled={busy} onClick={repair}>Test my repair</button>}{!fixed?.passed && !shown && <button disabled={busy} onClick={giveUp}>Show me</button>}</div>
        </div>}
        {shown && <div><p>{shown.kind}. This input shows it: <code>{inputs(q.params, shown.input ?? [])}</code></p><h3>The correct code</h3><pre><code>{shown.solution}</code></pre></div>}
        {(shown || won) && <div className="row"><button className={fixed?.passed || shown ? 'main' : ''} onClick={() => id ? go({ screen: 'train', game: 'bug' }) : next()}>Next bug</button><button onClick={() => go({ screen: 'solve', problem: q.problem, review: false })}>Open this question</button></div>}
      </section>
    </>
  )
}

interface Piece { key: number; text: string; depth: number }

function Build({ id, go, say }: Props) {
  const [track, setTrack] = useTrack(), [level, setLevel] = useLevel(), [placed, setPlaced] = useState<Piece[]>([]), [result, setResult] = useState<Checked | null>(null), [solution, setSolution] = useState(''), [busy, setBusy] = useState(false)
  const { q, next, live } = useQuestion<About & { head: string[]; pieces: string[] }>(id ? `/training/build?problem_id=${id}` : `/training/build?track=${track}&level=${level}`, say, () => { setPlaced([]); setResult(null); setSolution(''); setBusy(false) })
  const list = useRef<HTMLOListElement>(null)
  if (!q) return <><Pickers /><p className="soft">Cutting up a solution.</p></>
  function Pickers() { return id ? null : <div className="row"><Switch label="Language" value={track} options={TRACKS} onChange={setTrack} /><Switch label="Level" value={level} options={LEVELS} onChange={setLevel} /></div> }
  const sql = !!q.tables, left = q.pieces.map((text, key) => ({ text, key })).filter(p => !placed.some(x => x.key === p.key)), done = !!result?.passed || !!solution
  const change = (list: Piece[]) => { setPlaced(list); setResult(null) }
  const add = (p: { text: string; key: number }) => {
    const last = placed.at(-1), after = last ? Math.max(0, last.depth + (last.text.endsWith(':') ? 1 : /^(return|break|continue)\b/.test(last.text) ? -1 : 0)) : 0
    change([...placed, { ...p, depth: sql ? 0 : Math.max(0, after - (/^(else|elif|except|finally)\b/.test(p.text) && !last?.text.endsWith(':') && !/^(return|break|continue)\b/.test(last?.text ?? '') ? 1 : 0)) }])
  }
  const move = (i: number, by: number) => { const j = i + by; if (j < 0 || j >= placed.length) return; const l = [...placed]; [l[i], l[j]] = [l[j], l[i]]; change(l); requestAnimationFrame(() => list.current?.querySelectorAll<HTMLElement>('.piece')[j]?.focus()) }
  const indent = (i: number, by: number) => { if (!sql) change(placed.map((p, k) => k === i ? { ...p, depth: Math.min(6, Math.max(0, p.depth + by)) } : p)) }
  const keys = (e: KeyboardEvent, i: number) => {
    const job = { ArrowUp: () => move(i, -1), ArrowDown: () => move(i, 1), ArrowLeft: () => indent(i, -1), ArrowRight: () => indent(i, 1), Delete: () => change(placed.filter((_, k) => k !== i)), Backspace: () => change(placed.filter((_, k) => k !== i)) }[e.key]
    if (job && !done) { e.preventDefault(); job() }
  }
  const work = async (job: (current: () => boolean) => Promise<void>) => { if (busy) return; const current = live(); setBusy(true); try { await job(current) } catch (e) { if (current()) say(null, (e as Error).message) } finally { if (current()) setBusy(false) } }
  const check = () => work(async current => { const r = await api<Checked>(`/training/build/${q.problem}`, 'POST', { code: [...q.head, ...placed.map(p => (sql ? '' : ' '.repeat(8 + 4 * p.depth)) + p.text)].join('\n') }); if (!current()) return; setResult(r); say(r.passed ? 'combo' : 'block', r.passed ? 'Rebuilt. Now you could write it yourself.' : sql ? 'Not yet. Which part of a query comes first?' : 'Not yet. Check the order, then how far each line stands in.') })
  const giveUp = () => work(async current => { const r = await api<Shown>(`/training/${q.problem}/give-up`, 'POST', { game: 'build' }); if (current()) { setSolution(r.solution); say('point', 'Read it once, then try the next one.') } })
  return (
    <>
      <Pickers />
      <Question q={q} />
      <section className="sheet">
        <h2>Your solution</h2>
        {q.head.length > 0 && <pre className="head"><code>{q.head.join('\n')}</code></pre>}
        <ol className="built" ref={list}>{placed.map((p, i) => (
          <li key={p.key}><button className="piece" style={{ marginLeft: `${p.depth * 28}px` }} aria-label={`Line ${i + 1}, ${p.depth} steps in: ${p.text}`} onKeyDown={e => keys(e, i)}><code>{p.text}</code></button>
            {!done && <span className="tools"><button aria-label="Up" disabled={i === 0} onClick={() => move(i, -1)}>↑</button><button aria-label="Down" disabled={i === placed.length - 1} onClick={() => move(i, 1)}>↓</button>{!sql && <><button aria-label="Further left" disabled={!p.depth} onClick={() => indent(i, -1)}>←</button><button aria-label="Further right" onClick={() => indent(i, 1)}>→</button></>}<button aria-label="Take out" onClick={() => change(placed.filter(x => x.key !== p.key))}>✕</button></span>}
          </li>))}{!placed.length && <li className="soft">Choose the line that comes first.</li>}</ol>
        {left.length > 0 && !done && <><h3>Loose lines</h3><div className="loose">{left.map(p => <button key={p.key} className="piece" onClick={() => add(p)}><code>{p.text}</code></button>)}</div></>}
        {!done && placed.length > 0 && <p className="soft">With the keyboard: select a placed line, then use the arrow keys to move it and Delete to take it out.</p>}
        <div role="status">{result && (result.passed ? <p><strong>All {result.tests_total} tests pass.</strong></p> : <Failed r={result} params={q.params} />)}{solution && <pre><code>{solution}</code></pre>}</div>
        <div className="row">{!done && <><button className="main" disabled={busy || left.length > 0} onClick={check}>Check it</button><button disabled={busy} onClick={giveUp}>Show me</button></>}
          {done && <><button className="main" onClick={() => id ? go({ screen: 'train', game: 'build' }) : next()}>Next puzzle</button><button onClick={() => go({ screen: 'solve', problem: q.problem, review: false })}>Open this question</button></>}</div>
      </section>
    </>
  )
}

const ROUND = 5
const text = (v: Value) => Array.isArray(v.v) ? `[${v.v.join(', ')}]` : v.v
/** Spaces and the kind of quotes do not matter. */
const same = (a: string, b: string) => { const f = (t: string) => t.replace(/\s/g, '').replace(/"/g, "'"); return f(a) === f(b) || f(`'${a.trim()}'`) === f(b) }
interface Ask { step: Step; before?: Step; name: string; answer: string }

/** Places where the next line visibly changes a small value, spread over the whole run. */
export function questions(steps: Step[]): Ask[] {
  const found: Ask[] = []
  steps.slice(0, -1).forEach((s, i) => {
    const after = steps[i + 1]
    if (JSON.stringify(s.calls) !== JSON.stringify(after.calls)) return
    const changed = Object.entries(after.vars).filter(([k, v]) => { const t = text(v), old = s.vars[k]; return (v.t === 'scalar' || Array.isArray(v.v)) && !v.size && t.length <= 40 && !t.includes('...') && !t.includes('<') && (!old || text(old) !== t) })
    if (changed.length) { const [name, v] = changed[i % changed.length]; found.push({ step: s, before: steps[i - 1], name, answer: text(v) }) }
  })
  return found.length <= ROUND ? found : Array.from({ length: ROUND }, (_, i) => found[Math.floor(((i + Math.random()) * found.length) / ROUND)])
}

function Computer({ id, go, say }: Props) {
  const [m, setM] = useState<Method | null>(null), [trace, setTrace] = useState<Trace | null>(null), [asks, setAsks] = useState<Ask[]>([]), [at, setAt] = useState(0), [typed, setTyped] = useState(''), [verdict, setVerdict] = useState<boolean | null>(null), [right, setRight] = useState(0)
  const turn = useRef(0), box = useRef<HTMLInputElement>(null), nextButton = useRef<HTMLButtonElement>(null)
  const start = async (wanted?: string) => {
    const mine = ++turn.current
    setM(null); setAt(0); setTyped(''); setVerdict(null); setRight(0)
    try {
      const every = wanted ? [wanted] : (await api<Shelf[]>('/library')).filter(s => s.track === 'python').flatMap(s => s.methods.map(x => x.id)).sort(() => Math.random() - 0.5)
      // A few examples have too little to ask about.
      for (const one of every.slice(0, 8)) {
        const page = await api<Method>(`/methods/${one}`), t = await api<Trace>('/trace', 'POST', page.demo), list = questions(t.steps)
        if (mine !== turn.current) return
        if (list.length >= 3) { setTrace(t); setAsks(list); setM(page); say('think', 'You are the computer now. Do exactly what the line says, no more.'); return }
      }
      say('think', 'This example has too little to ask about. Pick another method.')
    } catch (e) { if (mine === turn.current) say(null, (e as Error).message) }
  }
  useEffect(() => { start(id); return () => { turn.current++ } }, [])
  useEffect(() => { if (verdict === null) box.current?.focus(); else nextButton.current?.focus() }, [verdict, at, m])
  if (!m) return <p className="soft">Starting the machine.</p>
  const ask = asks[at], over = at >= asks.length
  const check = (e: FormEvent) => { e.preventDefault(); if (verdict !== null || !typed.trim()) return; const ok = same(typed, ask.answer); setVerdict(ok); if (ok) setRight(n => n + 1); say(ok ? 'slash' : 'block', ok ? 'Exactly.' : `It becomes ${ask.answer}. Read the line once more.`) }
  const next = () => {
    if (at === asks.length - 1) { const won = right >= asks.length - 1; api('/training', 'POST', { game: 'computer', problem: m.id, won }).catch(e => say(null, e.message)); say(won ? 'combo' : 'think', won ? 'You run better than my old engine.' : 'Watch the replay once, then try again.') }
    setAt(at + 1); setTyped(''); setVerdict(null)
  }
  return (
    <section className="sheet">
      <div className="row"><h2>{m.title}</h2><span className="soft">{over ? `${right} of ${asks.length} right` : `Question ${at + 1} of ${asks.length}`}</span></div>
      <p><code>{m.demo.function}({m.demo.args.map(py).join(', ')})</code></p>
      <Editor key={m.id} code={m.demo.code} line={over ? null : ask.step.line} label="Example code" />
      {over ? <div className="row"><button className="main" onClick={() => start()}>Another method</button><button onClick={() => start(m.id)}>Same one again</button><button onClick={() => go({ screen: 'learn', method: m.id })}>Read about the method</button></div> : <>
        <div className="replay"><Drawing step={ask.step} before={ask.before} shapes={trace?.shapes} /></div>
        <p>This is the picture just before line {ask.step.line} runs. What is <code>{ask.name}</code> right after it?</p>
        <form className="row" onSubmit={check}><input ref={box} className="search mono" spellCheck={false} autoComplete="off" aria-label={`${ask.name} after this line`} readOnly={verdict !== null} value={typed} onChange={e => setTyped(e.target.value)} />{verdict === null ? <button className="main">Check</button> : <button key="next" ref={nextButton} type="button" className="main" onClick={next}>{at === asks.length - 1 ? 'Finish' : 'Next'}</button>}</form>
        {verdict !== null && <p role="status"><strong>{verdict ? 'Right.' : 'Not quite.'}</strong> <code>{ask.name}</code> is <code>{ask.answer}</code>.</p>}
      </>}
    </section>
  )
}

interface Costed { right: boolean; time: string; space: string | null; title: string; measured: { size: number; number: boolean; steps: number | null }[] }

function Cost({ go, say }: Props) {
  const [picked, setPicked] = useState(''), [v, setV] = useState<Costed | null>(null)
  const { q, next, live } = useQuestion<{ problem: string; code: string; options: string[] }>('/training/cost', say, () => { setPicked(''); setV(null) })
  useEffect(() => { say('think', 'If the input doubles, what happens to the work?') }, [])
  const rows = useMemo(() => v?.measured.filter(r => r.steps) ?? [], [v]), top = Math.max(1, ...rows.map(r => r.steps!))
  if (!q) return <p className="soft">Finding some code.</p>
  const pick = async (o: string) => { if (picked) return; const current = live(); setPicked(o); try { const r = await api<Costed>(`/training/cost/${q.problem}`, 'POST', { picked: o }); if (!current()) return; setV(r); say(r.right ? 'slash' : 'point', r.right ? 'Well judged.' : `It is ${r.time}. Look at how the steps grow.`) } catch (e) { if (current()) { setPicked(''); say(null, (e as Error).message) } } }
  return (
    <section className="sheet">
      <p>How does the time of this code grow with n, the size of its input?</p>
      <pre><code>{q.code}</code></pre>
      <div className="options three">{q.options.map(o => <button key={o} disabled={!!picked} className={v && o === v.time ? 'right' : v && o === picked ? 'off' : ''} onClick={() => pick(o)}>{o}{v && o === v.time && ' ✓'}{v && o === picked && !v.right && ' ✗'}</button>)}</div>
      {picked && !v && <p className="soft">Measuring it.</p>}
      {v && <div role="status">
        <p><strong>{v.right ? 'Right.' : `It is ${v.time}.`}</strong> This solves {v.title}{v.space && <>, with <code>{v.space}</code> extra memory</>}.</p>
        {rows.length > 1 && <><h3>Measured on this device</h3><ul className="race">{rows.map(r => <li key={r.size}><span>{r.number ? `Number ${r.size.toLocaleString()}` : `${r.size.toLocaleString()} values`}</span><span className="meter"><i style={{ width: `${(r.steps! / top) * 100}%` }} /></span><span>{r.steps!.toLocaleString()} lines run</span></li>)}</ul><p className="soft">Work inside of built-in functions such as sorted() is not counted here. Sorting costs O(n log n). The values of the input matter too, not only how many there are.</p></>}
        <div className="row"><button className="main" onClick={() => next()}>Next</button><button onClick={() => go({ screen: 'solve', problem: q.problem, review: false })}>Open this question</button></div>
      </div>}
    </section>
  )
}
