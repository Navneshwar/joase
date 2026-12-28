import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, type Data, type Failure, type Hint, type MistakeType, type Move, type Problem, type ProblemRow, type RunResult, type State, type Trace } from '../api'
import type { Go, Say } from '../App'
import { flush, keep } from '../drafts'
import { Grid, Network, Nodes, plainShape } from '../Drawing'
import { Editor } from '../Editor'
import { LEVEL, Switch } from '../ProblemList'
import { Prose } from '../Prose'
import { openLink } from '../link'
import { brief, inputs, pageFor, py } from '../python'
import { Replay } from '../Replay'
import { PHONE } from '../phone/host'
import { useSmall } from '../phone/small'
import { Rows, Schema, Tables } from '../Tables'
import { Lookup } from './Help'
import { Clock } from './Interview'

const STEP = ['', 'A question', 'The idea', 'How it works', 'The solution']
const NEXT = ['Ask for a hint', 'Tell me the idea', 'Explain how', 'Show the solution']
const KIND = { wrong_answer: 'Wrong answer', error: 'Your code stopped with an error', timeout: `Not finished after ${PHONE ? 12 : 5} seconds, so I stopped it`, memory: 'It used too much memory', output: 'It printed too much' }

type Pane = 'question' | 'code' | 'result'
interface Tried { actual: unknown; failure: Failure | null; stdout: string; known: boolean; expected: unknown }
interface Advice { id: string; title: string; line: number }
interface Way { code: string; slow: boolean; new: string[]; gone: string[] }
interface More { ways: Way[]; similar: ProblemRow[] }
interface Lap { size: number; number: boolean; mine: number | null; model: number | null }
interface Submit { id: number; at: string; passed: boolean; code: string; ms: number; label: string | null }

/** Draws the input of an example, if a picture says more than the brackets. */
function Sketch({ problem, input }: { problem: Problem; input: unknown[] }) {
  const parts = input.map((v, i) => {
    if (!Array.isArray(v) || !v.length) return null
    const kind = problem.kinds?.[i]
    if (kind === 'tree' || kind === 'list') return v.length <= 31 && <Nodes shape={plainShape(v, kind)} />
    if (kind) return null
    if (problem.network?.input === problem.params[i]) return <Network links={v as unknown[][]} oneWay={problem.network.one_way} />
    const row = v[0]
    // At least two equal rows of short values: a grid.
    if (!problem.network && v.length > 1 && v.length <= 10 && Array.isArray(row) && row.length > 2 && row.length <= 12 && v.every(r => Array.isArray(r) && r.length === row.length && r.every(x => !Array.isArray(x)))) return <Grid grid={(v as unknown[][]).map(r => r.map(x => typeof x === 'string' ? x : py(x)))} />
    return null
  })
  return parts.some(Boolean) ? <div className="sketch">{parts.map((p, i) => p && <figure key={i}>{parts.filter(Boolean).length > 1 && <figcaption>{problem.params[i]}</figcaption>}{p}</figure>)}</div> : null
}

/** Lines run by both programs on the same inputs. */
function Race({ laps, close }: { laps: Lap[]; close: () => void }) {
  const top = Math.max(1, ...laps.flatMap(l => [l.mine ?? 0, l.model ?? 0])), bar = (n: number | null, who: string) => <span className={`lap ${who}`}><span className="meter"><i style={{ width: `${((n ?? top) / top) * 100}%` }} /></span><small>{n ? n.toLocaleString() : 'stopped'}</small></span>
  return (
    <div className="result">
      <div className="row"><h2>Lines run, you against the model solution</h2><button className="plain" onClick={close}>Close</button></div>
      <ul className="race two">{laps.map(l => <li key={l.size}><span>{l.number ? 'Number ' : ''}{l.size.toLocaleString()}{l.number ? '' : l.size === 1 ? ' value' : ' values'}</span><div>{bar(l.mine, 'mine')}{bar(l.model, 'model')}</div></li>)}</ul>
      <p className="soft">The upper bar is yours. Work inside of built-in functions such as sorted() is not counted. “Stopped” means an error or more than 400,000 lines.</p>
    </div>
  )
}

interface Props { id: string; review: boolean; from?: 'today'; interview?: { id: number; ends: string }; state: State; go: Go; say: Say; still: boolean; refresh: () => void }

export function Solve({ id, review, from, interview, state, go, say, still, refresh }: Props) {
  const [problem, setProblem] = useState<Problem | null>(null), [result, setResult] = useState<RunResult | null>(null)
  const [busy, setBusy] = useState(false), [trace, setTrace] = useState<Trace | null>(null), [idea, setIdea] = useState(false), [line, setLine] = useState<number | null>(null)
  const [typing, setTyping] = useState(false), [solved, setSolved] = useState(false), [question, setQuestion] = useState(''), [types, setTypes] = useState<MistakeType[]>([])
  const [lookup, setLookup] = useState<string | null>(null), [own, setOwn] = useState(''), [tried, setTried] = useState<Tried | null>(null), [past, setPast] = useState<Submit[] | null>(null), [remark, setRemark] = useState(''), [laps, setLaps] = useState<Lap[] | null>(null), [advice, setAdvice] = useState<Advice[]>([]), [more, setMore] = useState<More | null>(null)
  const code = useRef(''), asking = useRef(false), turn = useRef(0), running = useRef(false), idle = useRef(0), again = useRef(false)
  // A new key starts the editor again, for example with an older version of the code.
  const [version, setVersion] = useState(0)
  // A phone shows one of the three at a time.
  const small = useSmall(), [pane, setPane] = useState<Pane>('question')
  const sql = problem?.lang === 'sql'

  useEffect(() => {
    let current = true
    flush().catch(() => {}).then(() => api<Problem>(`/problems/${id}?review=${review ? 1 : 0}${interview ? `&interview=${interview.id}` : ''}`)).then(p => {
      if (!current) return
      // Opened from somewhere else, while it is part of the running interview.
      if (p.interview && !interview) return go({ screen: 'solve', problem: id, review: true, interview: p.interview })
      again.current = p.again
      code.current = p.code
      setProblem(p); setSolved(p.solved && !p.again); setRemark(p.remark)
      if (!p.tables) setOwn(inputs(p.params, p.examples[0]?.input ?? []))
      say('think', interview ? 'Say your plan aloud before you type.' : p.again ? 'A review: the editor is empty on purpose. Your old code waits under Earlier tries.' : p.checklist.length ? 'Check your list of usual mistakes before you run all tests.' : p.tables ? 'What does one row of the answer stand for?' : 'Work out the smallest example by hand first.')
    }).catch(e => say(null, e.message))
    api<MistakeType[]>('/mistake-types').then(t => { if (current) setTypes(t) }).catch(() => {})
    return () => { current = false; turn.current++; clearTimeout(idle.current); flush().catch(() => {}) }
  }, [])

  // Working time: only while the window is in front and something happened in the last two minutes.
  const worked = useRef(0)
  useEffect(() => {
    let last = Date.now()
    const alive = () => { last = Date.now() }, events = ['keydown', 'pointermove', 'wheel'] as const
    events.forEach(e => addEventListener(e, alive))
    const t = setInterval(() => { if (!document.hidden && Date.now() - last < 120_000) worked.current += 5 }, 5000)
    return () => { clearInterval(t); events.forEach(e => removeEventListener(e, alive)); if (worked.current) api(`/problems/${id}/time`, 'POST', { seconds: Math.min(7200, worked.current) }).catch(() => {}) }
  }, [])

  const opened = !interview && (solved || !!problem?.solution_open)
  useEffect(() => {
    let current = true
    if (opened) api<More>(`/problems/${id}/more`).then(m => { if (current) setMore(m) }).catch(() => {})
    return () => { current = false }
  }, [opened])

  const change = (text: string) => {
    code.current = text
    setTyping(true)
    clearTimeout(idle.current); idle.current = window.setTimeout(() => setTyping(false), 900)
    keep(id, text, message => say(null, message), interview ? `?interview=${interview.id}` : again.current ? '?review=1' : '')
  }
  const run = async (mode: 'run' | 'submit') => {
    if (running.current) return
    running.current = true
    setPane('result')
    const mine = ++turn.current
    setBusy(true); setTrace(null); setTried(null); setPast(null); setLaps(null); setAdvice([])
    try {
      await flush()
      const seconds = Math.min(7200, worked.current)
      const r = await api<RunResult>(`/problems/${id}/run`, 'POST', { code: code.current, mode, seconds })
      worked.current -= seconds
      if (r.passed && mode === 'submit') refresh()
      if (mine !== turn.current) return
      setResult(r)
      running.current = false
      setBusy(false)
      const newCamp = !!problem?.topic && r.gold && !state.topics.some(t => t.id === problem.topic && t.gold)
      if (r.passed) {
        if (mode === 'submit') {
          setSolved(true); again.current = false
          if (!sql && !interview) api<Advice[]>(`/problems/${id}/advice`, 'POST', { code: code.current }).then(a => { if (mine === turn.current) setAdvice(a) }).catch(() => {})
          // The model solution and its cost are free to read now.
          if (!interview) api<Problem>(`/problems/${id}?review=0`).then(p => { if (mine === turn.current) setProblem(old => old && { ...old, solution: p.solution, method: p.method, method_title: p.method_title, time: p.time, space: p.space }) }).catch(() => {})
        }
        say(newCamp ? 'cheer' : r.move, mode === 'run' ? 'The examples pass. Now run all tests.' : newCamp ? 'You took the camp! Look at the mountain.' : r.beaten.length ? `All ${r.tests_total} tests pass. That is five problems in a row without “${(types.find(t => t.id === r.beaten[0])?.title ?? r.beaten[0]).toLowerCase()}”.` : r.tests_total === 1 ? 'The test passes.' : `All ${r.tests_total} tests pass.`)
        return
      }
      say(r.move, `${KIND[r.failure?.kind ?? 'wrong_answer']}.${interview ? '' : ' I am reading your code.'}`)
      const hit = Date.now()
      if (r.attempt_id !== null && !interview) {
        const p = await api<{ text: string; reminder: string | null; move: Move }>(`/attempts/${r.attempt_id}/pointer`, 'POST')
        // Let him finish the block before he speaks.
        await new Promise(done => setTimeout(done, Math.max(0, 1500 - (Date.now() - hit))))
        if (mine === turn.current) say(p.move, [p.reminder, p.text].filter(Boolean).join(' '))
      }
    } catch (e) { if (mine === turn.current) say(null, (e as Error).message) } finally { if (mine === turn.current) { running.current = false; setBusy(false) } }
  }
  const hint = async (step: number) => {
    if (asking.current) return
    asking.current = true
    try {
      const h = await api<Hint & { move: Move }>(`/problems/${id}/hint`, 'POST', { step })
      setProblem(p => p && { ...p, hints: [...p.hints.filter(x => x.step !== h.step), h], solution_open: h.step === 4 || p.solution_open })
      say(h.move, h.step === 4 ? 'Read it through, then solve this again tomorrow without it.' : h.step === 3 ? 'You can watch this idea move now. The button is below the hint.' : h.text)
    } catch (e) { say(null, (e as Error).message) } finally { asking.current = false }
  }
  const replay = async () => {
    // Replay the test that failed, unless it is empty or too big to watch.
    const failed = result?.failure?.input, size = JSON.stringify(failed ?? null).length
    try { await flush(); setIdea(false); setTrace(await api<Trace>(`/problems/${id}/trace`, 'POST', { code: code.current, args: failed && size > 5 && size < (sql ? 4000 : 300) ? failed : null })) } catch (e) { say(null, (e as Error).message) }
  }
  const watch = async () => { try { const t = await api<Trace>(`/problems/${id}/watch`, 'POST', {}); setIdea(true); setLine(null); setTrace(t); setPane('result'); say('point', 'Watch what changes in each step, and say why.') } catch (e) { say(null, (e as Error).message) } }
  const tryOwn = async (e: FormEvent) => {
    e.preventDefault()
    if (busy) return
    setBusy(true)
    try { setTried(await api<Tried>(`/problems/${id}/try`, 'POST', { code: code.current, input: own })) } catch (x) { say(null, (x as Error).message) } finally { setBusy(false) }
  }
  const race = async () => {
    if (busy) return
    setBusy(true); setTrace(null); setPast(null)
    try {
      const rows = await api<Lap[]>(`/problems/${id}/race`, 'POST', { code: code.current }), last = rows.findLast(r => r.mine && r.model)
      setLaps(rows)
      const times = last ? last.mine! / last.model! : 1
      say(times < 0.8 ? 'combo' : times > 3 ? 'think' : 'slash', times < 0.8 ? 'Fewer steps than the model solution. Show-off.' : times > 3 ? 'The model solution needs far fewer steps. Where does yours repeat itself?' : 'Neck and neck. Good code.')
    } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  const history = async () => { if (past) return setPast(null); try { setPast(await api<Submit[]>(`/problems/${id}/history`)) } catch (e) { say(null, (e as Error).message) } }
  const name = async (attempt: number, type: string) => {
    try {
      const label = await api<RunResult['label']>(`/attempts/${attempt}/label`, 'PATCH', { type })
      setResult(r => r?.attempt_id === attempt ? { ...r, label } : r)
    } catch (e) { say(null, (e as Error).message) }
  }
  const restore = (text: string) => { setPane('code'); change(text); setProblem(p => p && { ...p, code: text }); setVersion(v => v + 1) }
  const ask = async (e: FormEvent) => {
    e.preventDefault()
    if (!question.trim()) return
    say('think', 'Let me think.')
    try { const a = await api<{ text: string; move: Move }>('/chat', 'POST', { problem_id: id, message: question }); setQuestion(''); say(a.move, a.text) } catch (e) { say(null, (e as Error).message) }
  }

  if (!problem) return <p className="loading">Opening the problem.</p>
  const f = result?.failure, unlocked = Math.max(0, ...problem.hints.map(h => h.step)), page = f?.error ? pageFor(f.error) : null
  const free = solved || problem.solution_open
  const leave = () => go(interview ? { screen: 'interview' } : from === 'today' ? { screen: 'today' } : problem.topic === 'mine' ? { screen: 'own' } : problem.topic ? { screen: 'practice', topic: problem.topic } : { screen: 'roadmap' })
  return (
    <div className={`solve at-${pane}`}>
      {small && <div className="panes">
        <button className="back" aria-label={interview ? 'Back to the interview' : 'Leave this problem'} onClick={leave}>‹</button>
        <Switch<Pane> label="Show" value={pane} options={[['question', 'Question'], ['code', 'Code'], ['result', 'Result']]} onChange={setPane} />
        {interview && <Clock ends={interview.ends} done={() => go({ screen: 'interview' })} />}
      </div>}
      <section className="brief" aria-label="Problem">
        {!small && <div className="row"><button className="plain" onClick={leave}>{interview ? 'Back to the interview' : from === 'today' ? 'Back to today’s plan' : 'Leave this problem'}</button>{interview && <Clock ends={interview.ends} done={() => go({ screen: 'interview' })} />}</div>}
        <h1>{problem.title}</h1>
        <p className="soft">{[LEVEL[problem.difficulty], problem.asked, review && !interview && 'from your review list'].filter(Boolean).join(', ')}</p>
        <Prose text={problem.statement} />
        {problem.tables && <Schema tables={problem.tables} />}
        {problem.examples.map((x, i) => problem.tables
          ? <div className="example" key={i}><h2>Example {i + 1}</h2><Tables tables={problem.tables} data={x.input[0] as Data} /><Rows caption="Answer" columns={problem.columns ?? []} rows={x.output as unknown[][]} />{x.why && <p>{x.why}</p>}</div>
          : <div className="example" key={i}><h2>Example {i + 1}</h2><p><strong>Input:</strong> <code>{inputs(problem.params, x.input)}</code></p><Sketch problem={problem} input={x.input} /><p><strong>Output:</strong> <code>{py(x.output)}</code></p>{x.why && <p><strong>Explanation:</strong> {x.why}</p>}</div>)}
        {problem.constraints.length > 0 && <><h2>Constraints</h2><ul>{problem.constraints.map(c => <li key={c}><code>{c}</code></li>)}</ul></>}
        {!interview && <>
          {problem.link && <button className="plain" onClick={() => openLink(problem.link!.url).catch(e => say(null, e.message))}>{problem.link.title}</button>}
          {problem.checklist.length > 0 && <><h2>Your usual mistakes</h2><ul>{problem.checklist.map(c => <li key={c}>{c}</li>)}</ul></>}
          <h2>Hints</h2>
          {problem.hints.toSorted((a, b) => a.step - b.step).map(h => <div className="hint" key={h.step}><h3>{STEP[h.step]}</h3>{h.step === 4 ? <pre><code>{h.text}</code></pre> : <Prose text={h.text} />}</div>)}
          {unlocked < problem.hint_steps && <button onClick={() => hint(unlocked + 1)}>{NEXT[unlocked]}</button>}
          {unlocked === 3 && problem.hint_steps === 4 && <p className="soft">If you open the solution, this counts as solved only when you solve it again on a later day.</p>}
          {(unlocked >= 3 || free) && problem.hint_steps === 4 && <button onClick={watch}>Watch the idea move</button>}
          {problem.hint_steps === 4 && (unlocked >= 3 || free) && <button onClick={() => go({ screen: 'train', game: 'build', id })}>Rebuild it from loose lines</button>}
          {free && problem.method && <><h2>The method</h2><p><button className="plain" onClick={() => go({ screen: 'learn', method: problem.method! })}>{problem.method_title}</button>{problem.time && <>. Time <code>{problem.time}</code>, memory <code>{problem.space}</code></>}</p></>}
          {free && problem.solution && !problem.hints.some(h => h.step === 4) && <details><summary>Compare with the model solution</summary><pre><code>{problem.solution}</code></pre></details>}
          {free && more?.ways.map((w, i) => <details key={i}><summary>{more.ways.length > 1 ? `Another way (${i + 1})` : 'Another way to solve it'}{w.new.length > 0 && `: with ${w.new.join(', ')}`}</summary>
            <p>{w.gone.length > 0 && `It does without ${w.gone.join(' and ')}. `}{w.slow ? 'It is easy to understand, but too slow for big inputs.' : 'It passes all tests too. Which one would you explain in an interview, and why?'}</p><pre><code>{w.code}</code></pre></details>)}
          {free && more && more.similar.length > 0 && <><h2>Use the same idea on</h2><ul className="links">{more.similar.map(p => <li key={p.id}><button className="plain" onClick={() => go({ screen: 'solve', problem: p.id, review: false })}>{p.title}</button> <span className="soft">{LEVEL[p.difficulty]}</span></li>)}</ul></>}
          <details open={!!remark}><summary>My notes on this problem</summary><textarea rows={4} aria-label="My notes on this problem" maxLength={20000} value={remark} onChange={e => setRemark(e.target.value)} onBlur={() => api(`/problems/${id}/remark`, 'PUT', { text: remark }).catch(e => say(null, e.message))} /></details>
        </>}
      </section>
      <section className="work" aria-label="Your code">
        <Editor key={version} code={problem.code} onChange={change} onRun={() => run('run')} onSubmit={() => run('submit')} lang={problem.lang} label={`Your ${sql ? 'SQL' : 'Python'} code. Press Escape, then Tab, to leave the editor.`} line={trace ? (idea ? null : line) : f?.line ?? null} bad={!trace} />
        <div className="row more">
          {!small && <button className="main" disabled={busy} onClick={() => run('submit')} title="Ctrl + Shift + Enter">Run all tests</button>}
          {!small && <button disabled={busy} onClick={() => run('run')} title="Ctrl + Enter">Run examples</button>}
          <button onClick={trace ? () => setTrace(null) : replay}>{trace ? 'Close replay' : sql ? 'Replay my query' : 'Replay my code'}</button>
          {!interview && <button aria-expanded={lookup !== null} onClick={() => setLookup(lookup === null ? '' : null)}>Look up</button>}
          {!interview && <button className="plain" onClick={history} aria-expanded={!!past}>Earlier tries</button>}
          {free && !interview && !sql && problem.solution && <button className="plain" disabled={busy} onClick={race}>Race the model solution</button>}
          {busy && <span className="soft">Running</span>}
        </div>
        {trace ? <Replay trace={trace} still={still} quality={state.settings.quality} paused={typing} onLine={setLine} /> : past ? (
          <div className="result">
            <h2>Earlier tries</h2>
            {!past.length && <p>You have not run all tests yet.</p>}
            {past.map(a => <details key={a.id}><summary>{new Date(a.at).toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}: {a.passed ? `passed in ${a.ms} ms` : a.label ?? 'failed'}</summary><pre><code>{a.code}</code></pre><button onClick={() => restore(a.code)}>Put this in the editor</button></details>)}
          </div>
        ) : laps ? <Race laps={laps} close={() => setLaps(null)} /> : (
          <div className="result" role="status">
            {result && <>
              <h2>{result.passed ? 'Passed' : KIND[f?.kind ?? 'wrong_answer']}</h2>
              <p>{result.tests_passed} of {result.tests_total} tests passed in {Math.round(result.ms)} ms.{result.passed && solved && result.seconds !== null && result.seconds >= 60 && ` You worked on it for ${Math.round(result.seconds / 60)} ${Math.round(result.seconds / 60) === 1 ? 'minute' : 'minutes'}.`}</p>
              {result.passed && solved && from === 'today' && !interview && <div><button className="main" onClick={leave}>Go on with today’s plan</button></div>}
              {f && (sql ? <>
                {f.kind !== 'wrong_answer' && f.error && <p><code>{f.error}</code></p>}
                <div className="compare">
                  {Array.isArray(f.actual) && <Rows caption="Your rows" columns={f.columns ?? []} rows={(f.actual as unknown[][]).slice(0, 20)} total={f.actual.length} />}
                  <Rows caption="Expected rows" columns={problem.columns ?? []} rows={(f.expected as unknown[][]).slice(0, 20)} total={(f.expected as unknown[]).length} />
                </div>
                <details><summary>The tables of this test</summary><Tables tables={problem.tables!} data={f.input[0] as Data} /></details>
              </> : <dl>
                <dt>Input</dt><dd><code>{inputs(problem.params, f.input)}</code></dd>
                <dt>Expected</dt><dd><code>{brief(py(f.expected))}</code></dd>
                {f.kind === 'wrong_answer' && <><dt>Output</dt><dd><code>{brief(py(f.actual))}</code></dd></>}
                {f.kind !== 'wrong_answer' && f.error && <><dt>Error</dt><dd><code>{f.error}</code>{f.line !== null && ` on line ${f.line}`}</dd></>}
              </dl>)}
              {page && !interview && <button className="plain" onClick={() => setLookup(page)}>What does this error mean?</button>}
              {result.label && result.label.type !== 'other' && <p>Kind of mistake: {result.label.title}. You have made it {result.label.count === 1 ? 'once' : `${result.label.count} times`}. <button className="plain" onClick={() => go({ screen: 'journal' })}>Not right? Fix it in the Journal</button></p>}
              {result.label?.type === 'other' && result.attempt_id !== null && !interview && <label>What went wrong? <select value="" onChange={e => name(result.attempt_id!, e.target.value)}><option value="" disabled>Choose, and I will remind you next time</option>{types.filter(t => t.id !== 'other' && t.langs.includes(problem.lang)).map(t => <option key={t.id} value={t.id}>{t.title}</option>)}</select></label>}
              {advice.length > 0 && <div className="advice"><h3>How a professional would write it</h3><ul className="links">{advice.map(a => <li key={a.id}>Line {a.line}: <button className="plain" onClick={() => go({ screen: 'learn', tool: a.id })}>{a.title}</button></li>)}</ul></div>}
              {result.stdout && <><h3>What you printed</h3><pre>{result.stdout}</pre></>}
            </>}
            {!sql && <form className="own-input" onSubmit={tryOwn}>
              <label>Try your own input<input value={own} spellCheck={false} onChange={e => setOwn(e.target.value)} /></label><button disabled={busy}>Try it</button>
              {tried && <dl>
                {tried.failure ? <><dt>Error</dt><dd><code>{tried.failure.error}</code>{tried.failure.line !== null && ` on line ${tried.failure.line}`}</dd></> : <><dt>Output</dt><dd><code>{brief(py(tried.actual))}</code></dd></>}
                {tried.known && <><dt>Right answer</dt><dd><code>{brief(py(tried.expected))}</code></dd></>}
                {tried.stdout && <><dt>Printed</dt><dd><pre>{tried.stdout}</pre></dd></>}
              </dl>}
            </form>}
          </div>
        )}
      </section>
      <section className="side" aria-label="Help and questions">
        {lookup !== null && <Lookup start={lookup} close={() => setLookup(null)} />}
        {free && !interview && lookup === null && state.ai.status === 'ready' && <form className="ask" onSubmit={ask}><label>Ask about this problem<input value={question} maxLength={500} onChange={e => setQuestion(e.target.value)} /></label><button>Ask</button></form>}
      </section>
      {small && <div className="run-bar">
        {pane === 'question' && !interview && unlocked < problem.hint_steps
          ? <button onClick={() => hint(unlocked + 1)}>{NEXT[unlocked]}</button>
          : <button disabled={busy} onClick={() => run('run')}>Run examples</button>}
        {pane === 'question'
          ? <button className="main" onClick={() => setPane('code')}>Write the code</button>
          : <button className="main" disabled={busy} onClick={() => run('submit')}>Run all tests</button>}
      </div>}
    </div>
  )
}
