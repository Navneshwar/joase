import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, type Hint, type Move, type Problem, type RunResult, type State, type Trace } from '../api'
import type { Go, Say } from '../App'
import { flush, keep } from '../drafts'
import { Editor } from '../Editor'
import { Prose } from '../Prose'
import { openLink } from '../link'
import { brief, inputs, py } from '../python'
import { Replay } from '../Replay'

const STEP = ['', 'A question', 'The idea', 'How it works', 'The solution']
const NEXT = ['Ask for a hint', 'Tell me the idea', 'Explain how', 'Show the solution']
const KIND = { wrong_answer: 'Wrong answer', error: 'Your code stopped with an error', timeout: 'Not finished after 5 seconds, so I stopped it', memory: 'It used too much memory', output: 'It printed too much' }

export function Solve({ id, review, state, go, say, still, refresh }: { id: string; review: boolean; state: State; go: Go; say: Say; still: boolean; refresh: () => void }) {
  const [problem, setProblem] = useState<Problem | null>(null), [result, setResult] = useState<RunResult | null>(null)
  const [busy, setBusy] = useState(false), [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null)
  const [typing, setTyping] = useState(false), [solved, setSolved] = useState(false), [question, setQuestion] = useState(''), [types, setTypes] = useState<Record<string, string>>({})
  const code = useRef(''), asking = useRef(false), turn = useRef(0), running = useRef(false), idle = useRef(0)

  useEffect(() => {
    let current = true
    flush().catch(() => {}).then(() => api<Problem>(`/problems/${id}?review=${review ? 1 : 0}`)).then(p => {
      if (!current) return
      code.current = p.code
      setProblem(p); setSolved(p.status === 'solved')
      say('think', p.checklist.length ? 'Check your list on the left before you run all tests.' : 'Work out the smallest example by hand first.')
    }).catch(e => say(null, e.message))
    api<{ id: string; title: string }[]>('/mistake-types').then(t => { if (current) setTypes(Object.fromEntries(t.map(x => [x.id, x.title]))) }).catch(() => {})
    return () => { current = false; turn.current++; clearTimeout(idle.current); flush().catch(() => {}) }
  }, [])

  const change = (text: string) => {
    code.current = text
    setTyping(true)
    clearTimeout(idle.current); idle.current = window.setTimeout(() => setTyping(false), 900)
    keep(id, text, message => say(null, message))
  }
  const run = async (mode: 'run' | 'submit') => {
    if (running.current) return
    running.current = true
    const mine = ++turn.current
    setBusy(true); setTrace(null)
    try {
      await flush()
      const r = await api<RunResult>(`/problems/${id}/run`, 'POST', { code: code.current, mode })
      if (r.passed && mode === 'submit') refresh()
      if (mine !== turn.current) return
      setResult(r)
      running.current = false
      setBusy(false)
      const newCamp = !!problem?.topic && r.gold && !state.topics.some(t => t.id === problem.topic && t.gold)
      if (r.passed) {
        if (mode === 'submit') setSolved(true)
        say(newCamp ? 'cheer' : r.move, mode === 'run' ? 'The examples pass. Now run all tests.' : newCamp ? 'You took the camp! Look at the mountain.' : r.beaten.length ? `All ${r.tests_total} tests pass. That is five problems in a row without “${(types[r.beaten[0]] ?? r.beaten[0]).toLowerCase()}”.` : `All ${r.tests_total} tests pass.`)
        return
      }
      say(r.move, `${KIND[r.failure?.kind ?? 'wrong_answer']}. I am reading your code.`)
      const hit = Date.now()
      if (r.attempt_id !== null) {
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
      say(h.move, h.step === 4 ? 'Read it through, then solve this again tomorrow without it.' : h.text)
    } catch (e) { say(null, (e as Error).message) } finally { asking.current = false }
  }
  const replay = async () => {
    // Replay the test that failed, unless it is empty or too big to watch.
    const failed = result?.failure?.input, size = JSON.stringify(failed ?? null).length
    try { await flush(); setTrace(await api<Trace>(`/problems/${id}/trace`, 'POST', { code: code.current, args: failed && size > 5 && size < 300 ? failed : null })) } catch (e) { say(null, (e as Error).message) }
  }
  const ask = async (e: FormEvent) => {
    e.preventDefault()
    if (!question.trim()) return
    say('think', 'Let me think.')
    try { const a = await api<{ text: string; move: Move }>('/chat', 'POST', { problem_id: id, message: question }); setQuestion(''); say(a.move, a.text) } catch (e) { say(null, (e as Error).message) }
  }

  if (!problem) return <p className="loading">Opening the problem.</p>
  const f = result?.failure, unlocked = Math.max(0, ...problem.hints.map(h => h.step))
  return (
    <div className="solve">
      <section className="brief" aria-label="Problem">
        <button className="plain" onClick={() => go(problem.topic === 'mine' ? { screen: 'own' } : problem.topic ? { screen: 'practice', topic: problem.topic } : { screen: 'roadmap' })}>Leave this problem</button>
        <h1>{problem.title}</h1>
        <p className="soft">{{ easy: 'Easy', medium: 'Medium', hard: 'Hard', own: 'Added by you' }[problem.difficulty]}{review && ', from your review list'}</p>
        <Prose text={problem.statement} />
        {problem.link && <button className="plain" onClick={() => openLink(problem.link!.url).catch(e => say(null, e.message))}>{problem.link.title}</button>}
        {problem.examples.map((x, i) => <div className="example" key={i}><h2>Example {i + 1}:</h2><p><strong>Input:</strong> <code>{inputs(problem.params, x.input)}</code></p><p><strong>Output:</strong> <code>{py(x.output)}</code></p>{x.why && <p><strong>Explanation:</strong> {x.why}</p>}</div>)}
        {problem.constraints.length > 0 && <><h2>Constraints:</h2><ul>{problem.constraints.map(c => <li key={c}><code>{c}</code></li>)}</ul></>}
        {problem.checklist.length > 0 && <><h2>Your usual mistakes</h2><ul>{problem.checklist.map(c => <li key={c}>{c}</li>)}</ul></>}
        <h2>Hints</h2>
        {problem.hints.toSorted((a, b) => a.step - b.step).map(h => <div className="hint" key={h.step}><h3>{STEP[h.step]}</h3>{h.step === 4 ? <pre><code>{h.text}</code></pre> : <Prose text={h.text} />}</div>)}
        {unlocked < problem.hint_steps && <button onClick={() => hint(unlocked + 1)}>{NEXT[unlocked]}</button>}
        {unlocked === 3 && problem.hint_steps === 4 && <p className="soft">If you open the solution, this counts as solved only when you solve it again on a later day.</p>}
      </section>
      <section className="work" aria-label="Your code">
        <Editor code={problem.code} onChange={change} onRun={() => run('run')} label="Your Python code. Press Escape, then Tab, to leave the editor." line={trace ? line : f?.line ?? null} bad={!trace} />
        <div className="row">
          <button className="main" disabled={busy} onClick={() => run('submit')}>Run all tests</button>
          <button disabled={busy} onClick={() => run('run')}>Run examples</button>
          <button onClick={trace ? () => setTrace(null) : replay}>{trace ? 'Close replay' : 'Replay my code'}</button>
          <span className="soft">{busy ? 'Running' : 'Ctrl + Enter runs the examples'}</span>
        </div>
        <div className="result" role="status">
          {result && <>
            <h2>{result.passed ? 'Passed' : KIND[f?.kind ?? 'wrong_answer']}</h2>
            <p>{result.tests_passed} of {result.tests_total} tests passed in {Math.round(result.ms)} ms.</p>
            {f && <dl>
              <dt>Input</dt><dd><code>{inputs(problem.params, f.input)}</code></dd>
              <dt>Expected</dt><dd><code>{brief(py(f.expected))}</code></dd>
              {f.kind === 'wrong_answer' && <><dt>Output</dt><dd><code>{brief(py(f.actual))}</code></dd></>}
              {f.kind !== 'wrong_answer' && f.error && <><dt>Error</dt><dd><code>{f.error}</code>{f.line !== null && ` on line ${f.line}`}</dd></>}
            </dl>}
            {result.label && <p>Kind of mistake: {result.label.title}. You have made it {result.label.count === 1 ? 'once' : `${result.label.count} times`}. <button className="plain" onClick={() => go({ screen: 'journal' })}>Not right? Fix it in the Journal</button></p>}
            {result.stdout && <><h3>What you printed</h3><pre>{result.stdout}</pre></>}
          </>}
        </div>
      </section>
      <section className="side" aria-label="Replay and questions">
        {trace && <Replay trace={trace} still={still} quality={state.settings.quality} paused={typing} onLine={setLine} />}
        {(solved || problem.solution_open) && state.ai.status === 'ready' && <form className="ask" onSubmit={ask}><label>Ask about this problem<input value={question} maxLength={500} onChange={e => setQuestion(e.target.value)} /></label><button>Ask</button></form>}
      </section>
    </div>
  )
}
