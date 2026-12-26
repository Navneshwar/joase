import { useEffect, useRef, useState } from 'react'
import { api, type Tool, type ToolRow, type Theory, type Method, type MethodRow, type Problem, type Shelf, type State, type Trace } from '../api'
import type { Go, Say } from '../App'
import { useTrack } from '../camps'
import { Editor } from '../Editor'
import { ProblemList, Switch, TRACKS } from '../ProblemList'
import { Prose } from '../Prose'
import { inputs, py } from '../python'
import { Replay } from '../Replay'
import { Rows, Schema, Tables } from '../Tables'

interface Props { tool?: string; theory?: string; state: State; method?: string; quiz?: boolean; go: Go; say: Say; still: boolean }

export function Learn({ state, tool, theory: one, method, quiz, go, say, still }: Props) {
  const [track, setTrack] = useTrack(), [shelves, setShelves] = useState<Shelf[]>([]), [search, setSearch] = useState(''), [tools, setTools] = useState<ToolRow[]>([]), [view, setView] = useState<'methods' | 'tools' | 'theory'>(() => { const v = localStorage.getItem('joase.learn'); return one ? 'theory' : v === 'tools' || v === 'theory' ? v : 'methods' }), [theory, setTheory] = useState<Theory[]>([])
  useEffect(() => { if (!method && !quiz && !tool) { api<Shelf[]>('/library').then(setShelves).catch(e => say(null, e.message)); api<ToolRow[]>('/tools').then(setTools).catch(() => {}); api<Theory[]>('/theory').then(setTheory).catch(() => {}) } }, [method, quiz, tool])
  if (tool) return <ToolPage key={tool} id={tool} state={state} go={go} say={say} still={still} />
  if (method) return <MethodPage key={method} id={method} state={state} go={go} say={say} still={still} />
  if (quiz) return <Quiz go={go} say={say} />
  const wanted = search.trim().toLowerCase(), fits = (m: MethodRow) => !wanted || `${m.title} ${m.idea}`.toLowerCase().includes(wanted)
  const shown = shelves.filter(s => s.track === track).map(s => ({ ...s, methods: s.methods.filter(fits) })).filter(s => s.methods.length)
  const known = theory.filter(t => !wanted || `${t.q} ${t.a}`.toLowerCase().includes(wanted))
  const pro = tools.filter(t => t.track === track && (!wanted || `${t.title} ${t.when}`.toLowerCase().includes(wanted)))
  return (
    <div className="page">
      <h1>{view === 'theory' ? 'Core subjects' : view === 'tools' ? 'Learn the pro tools' : 'Learn a method'}</h1>
      <p>{view === 'theory' ? 'Short theory questions that many interviews ask besides coding, above all for a first job. Say your answer aloud, then open ours.' : view === 'tools' ? 'What professionals write instead of a long loop. Each page shows both ways and lets you do the rewrite yourself.' : 'Each page explains one method with a moving picture, its cost, the usual mistakes and the interview questions it solves.'}</p>
      <div className="row">
        <Switch label="What to learn" value={view} options={[['methods', 'Methods'], ['tools', 'Pro tools'], ['theory', 'Core subjects']]} onChange={v => { localStorage.setItem('joase.learn', v); setView(v) }} />
        {view !== 'theory' && <Switch label="Language" value={track} options={TRACKS} onChange={setTrack} />}
        <input className="search" type="search" placeholder="Search everything here" aria-label="Search methods, tools and subjects" value={search} onChange={e => setSearch(e.target.value)} />
        {view === 'theory' ? <button onClick={() => go({ screen: 'train', game: 'cards', id: 'theory' })}>Practise them as cards</button> : <button onClick={() => go({ screen: 'learn', quiz: true })}>Quiz: which method fits?</button>}
      </div>
      {(view === 'theory' || wanted) && [...new Set(known.map(t => t.subject))].map(s => { const items = known.filter(t => t.subject === s); return <section key={s}><h2>{s}</h2><p className="soft">{items.length === 1 ? '1 question' : `${items.length} questions`}{items.some(t => t.level !== null) && `, ${items.filter(t => (t.level ?? 0) >= 3).length} well known`}</p>
        {items.map(t => <details key={t.id} className="ask-me" open={t.id === one} ref={t.id === one ? el => el?.scrollIntoView({ block: 'center' }) : undefined}><summary>{t.q}</summary><Prose text={t.a} /></details>)}</section> })}
      {pro.length > 0 && (view === 'tools' || wanted) && <section><h2>Pro tools</h2><p className="soft">{pro.filter(t => t.done).length} of {pro.length} learned.</p>
        <ul className="shelf">{pro.map(t => <li key={t.id}><button onClick={() => go({ screen: 'learn', tool: t.id })}><strong>{t.title}</strong><span>{t.when.replaceAll('`', '')}</span><small>{t.done ? 'Learned ✓' : t.group}</small></button></li>)}</ul></section>}
      {(view === 'methods' || wanted) && shown.map(s => (
        <section key={s.id}>
          <h2>{s.title}</h2>
          <ul className="shelf">{s.methods.map(m => (
            <li key={m.id}><button onClick={() => go({ screen: 'learn', method: m.id })}><strong>{m.title}</strong><span>{m.idea.split('. ')[0].replace(/\.$/, '')}.</span><small>{m.solved} of {m.total} solved</small><i style={{ width: `${m.total ? (m.solved / m.total) * 100 : 0}%` }} /></button></li>
          ))}</ul>
        </section>
      ))}
      {shelves.length > 0 && !shown.length && !pro.length && !known.length && <p>Nothing fits these words.</p>}
    </div>
  )
}

function MethodPage({ id, state, go, say, still }: { id: string; state: State; go: Go; say: Say; still: boolean }) {
  const [m, setM] = useState<Method | null>(null), [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null)
  useEffect(() => {
    let current = true
    api<Method>(`/methods/${id}`).then(x => { if (current) { setM(x); say('point', 'Read the idea, then play the example.') } }).catch(e => say(null, e.message))
    return () => { current = false }
  }, [id])
  if (!m) return <p className="loading">Opening the page.</p>
  const play = () => api<Trace>('/trace', 'POST', m.demo).then(setTrace).catch(e => say(null, e.message))
  const list = (rows: string[]) => <ul>{rows.map(x => <li key={x}><Prose text={x} /></li>)}</ul>
  return (
    <div className="lesson">
      <article>
        <button className="plain" onClick={() => go({ screen: 'learn' })}>All methods</button>
        <h1>{m.title}</h1>
        <p className="soft">{m.topic_title}</p>
        <Prose text={m.idea} />
        {m.time && <p className="cost"><span>Time <b>{m.time}</b></span><span>Memory <b>{m.space}</b></span><button className="plain" onClick={() => go({ screen: 'help', page: 'how-fast' })}>What does this mean?</button></p>}
        <h2>Use it when you see</h2>{list(m.signs)}
        <h2>How it works</h2><ol>{m.steps.map(x => <li key={x}><Prose text={x} /></li>)}</ol>
        <h2>Usual mistakes</h2>{list(m.traps)}
        <h2>Practise it</h2>
        <ProblemList rows={m.problems} open={p => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })} />
      </article>
      <aside>
        <h2>See it move</h2>
        <Editor key={m.id} code={m.demo.code} line={line} label="Example code" lang={m.track} />
        {trace ? <Replay trace={trace} still={still} quality={state.settings.quality} onLine={setLine} /> : <div className="row"><button className="main" onClick={play}>Play the example</button>{m.track === 'python' && <button onClick={() => go({ screen: 'train', game: 'computer', id: m.id })}>Be the computer</button>}</div>}
        {m.demo.tables && !trace && <Tables tables={m.demo.tables} data={m.demo.args[0] as Record<string, unknown[][]>} />}
      </aside>
    </div>
  )
}

/** One tool: the long way, the professional way, and a rewrite to do yourself. */
function ToolPage({ id, state, go, say, still }: { id: string; state: State; go: Go; say: Say; still: boolean }) {
  const [t, setT] = useState<Tool | null>(null), [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null), [open, setOpen] = useState(false), [result, setResult] = useState<{ ok: boolean; text: string } | null>(null), [busy, setBusy] = useState(false)
  const code = useRef('')
  useEffect(() => {
    let current = true
    api<Tool>(`/tools/${id}`).then(x => { if (current) { code.current = x.before; setT(x); say('point', 'First try the rewrite yourself. Then look at how a professional writes it.') } }).catch(e => say(null, e.message))
    return () => { current = false }
  }, [id])
  if (!t) return <p className="loading">Opening the page.</p>
  const check = async () => {
    if (busy) return
    setBusy(true)
    try { const r = await api<{ ok: boolean; text: string }>(`/tools/${id}/check`, 'POST', { code: code.current }); setResult(r); if (r.ok) setOpen(true); say(r.ok ? 'combo' : 'block', r.ok ? 'That is how it is done.' : 'Not yet. The line under the editor says why.') } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  return (
    <div className="page">
      <button className="plain" onClick={() => go({ screen: 'learn' })}>All methods and tools</button>
      <h1>{t.title}</h1>
      <Prose text={t.what} />
      <div><strong>Reach for it when</strong><Prose text={t.when} /></div>
      <section className="sheet">
        <h2>Rewrite it</h2>
        <p>This is the long way. Change it so that it does the same with the new tool.</p>
        <Editor key={t.id} code={t.before} label={`Rewrite this with ${t.title}`} lang={t.track} onChange={c => { code.current = c }} onRun={check} onSubmit={check} />
        {t.demo.tables && <details><summary>The table Sale</summary><Tables tables={t.demo.tables} data={t.demo.args[0] as Record<string, unknown[][]>} /></details>}
        <div className="row"><button className="main" disabled={busy} onClick={check}>Check my version</button>{!open && <button onClick={() => setOpen(true)}>Show the professional way</button>}</div>
        {result && <p role="status"><strong>{result.ok ? 'Yes.' : 'Not yet.'}</strong> {result.text}</p>}
      </section>
      {open && <section className="sheet">
        <div className="versus"><div><h2>The long way</h2><pre><code>{t.before}</code></pre></div><div className="pro"><h2>The professional way</h2><pre><code>{t.after}</code></pre></div></div>
        <p><strong>Watch out:</strong></p><Prose text={t.trap} />
        {trace ? <><Editor key={`${t.id}demo`} code={t.after} line={line} label="Example code" lang={t.track} /><Replay trace={trace} still={still} quality={state.settings.quality} onLine={setLine} /></> : <div><button onClick={() => api<Trace>('/trace', 'POST', t.demo).then(setTrace).catch(e => say(null, e.message))}>See it move</button></div>}
      </section>}
      {t.problems.length > 0 && <section><h2>Interview questions where it helps</h2><ProblemList rows={t.problems} open={p => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })} /></section>}
    </div>
  )
}

interface Asked extends Pick<Problem, 'statement' | 'examples' | 'params' | 'tables' | 'columns'> { problem: string; options: { id: string; title: string }[] }
interface Verdict { right: boolean; method: string; title: string; idea: string; signs: string[]; problem_title: string }

function Quiz({ go, say }: { go: Go; say: Say }) {
  const [track, setTrack] = useTrack(), [q, setQ] = useState<Asked | null>(null), [picked, setPicked] = useState(''), [verdict, setVerdict] = useState<Verdict | null>(null), [score, setScore] = useState([0, 0])
  // Only the answer to the newest request may change the page.
  const turn = useRef(0)
  const next = () => { const mine = ++turn.current; setVerdict(null); setPicked(''); api<Asked>(`/quiz?track=${track}`).then(x => { if (mine === turn.current) setQ(x) }).catch(e => say(null, e.message)) }
  useEffect(() => { setQ(null); next(); say('think', 'Read the question. Which method would you try first?') }, [track])
  const pick = async (id: string) => {
    if (picked || !q) return
    const mine = turn.current
    setPicked(id)
    try {
      const v = await api<Verdict>('/quiz', 'POST', { problem: q.problem, picked: id })
      if (mine !== turn.current) return
      setVerdict(v); setScore(([a, b]) => [a + Number(v.right), b + 1])
      say(v.right ? 'slash' : 'point', v.right ? 'Well seen.' : `Look for these signs next time: ${v.signs[0].toLowerCase()}`)
    } catch (e) { setPicked(''); say(null, (e as Error).message) }
  }
  return (
    <div className="page">
      <button className="plain" onClick={() => go({ screen: 'learn' })}>All methods</button>
      <h1>Which method fits?</h1>
      <div className="row"><Switch label="Language" value={track} options={TRACKS} onChange={setTrack} />{score[1] > 0 && <span className="soft">{score[0]} of {score[1]} right</span>}</div>
      {q && (
        <section className="sheet">
          <Prose text={q.statement} />
          {q.tables ? <><Schema tables={q.tables} /><Rows caption="Answer" columns={q.columns ?? []} rows={q.examples[0].output as unknown[][]} /></>
            : <p><code>{inputs(q.params, q.examples[0].input)}</code> gives <code>{py(q.examples[0].output)}</code></p>}
          <div className="options">{q.options.map(o => <button key={o.id} disabled={!!picked} className={verdict && o.id === verdict.method ? 'right' : verdict && o.id === picked ? 'off' : ''} onClick={() => pick(o.id)}>{o.title}{verdict && o.id === verdict.method && ' ✓'}{verdict && o.id === picked && !verdict.right && ' ✗'}</button>)}</div>
          {verdict && (
            <div role="status">
              <p><strong>{verdict.right ? 'Right.' : `It is ${verdict.title}.`}</strong> {verdict.idea}</p>
              <p className="soft">This question is known as {verdict.problem_title}.</p>
              <div className="row"><button className="main" onClick={next}>Next question</button><button onClick={() => go({ screen: 'solve', problem: q.problem, review: false })}>Solve it now</button><button onClick={() => go({ screen: 'learn', method: verdict.method })}>Read about the method</button></div>
            </div>
          )}
        </section>
      )}
    </div>
  )
}
