import { useEffect, useState, type FormEvent } from 'react'
import { api, type InterviewRun, type Track } from '../api'
import type { Go, Say } from '../App'
import { useTrack } from '../camps'
import { LEVEL, Switch, TRACKS } from '../ProblemList'

export function Clock({ ends, done }: { ends: string; done: () => void }) {
  const left = () => Math.max(0, Math.round((new Date(ends).getTime() - Date.now()) / 1000)), [now, setNow] = useState(left)
  useEffect(() => { const t = setInterval(() => { const n = left(); setNow(n); if (!n) { clearInterval(t); done() } }, 1000); return () => clearInterval(t) }, [ends])
  return <strong className={`clock${now < 300 ? ' late' : ''}`} role="timer">{Math.floor(now / 60)}:{String(now % 60).padStart(2, '0')}</strong>
}

const LEVELS = [['mixed', 'Mixed'], ['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']] as const

const VERDICT = { won: 'You beat your friend.', lost: 'Your friend was better this time.', draw: 'A draw. Another test has to decide.' }
const minute = (m: number | null) => m === null ? 'Not solved' : `Minute ${m}`

/** Both results side by side. */
const Duel = ({ run }: { run: InterviewRun }) => (
  <table className="duel"><caption>{VERDICT[run.verdict!]}</caption><thead><tr><th scope="col">Question</th><th scope="col">You</th><th scope="col">Your friend</th></tr></thead>
    <tbody>{run.problems.map((p, i) => <tr key={p.id}><th scope="row">{p.title}</th><td>{minute(p.minute)}</td><td>{minute(run.rival![i])}</td></tr>)}</tbody></table>
)

function Challenge({ run, say }: { run: InterviewRun; say: Say }) {
  const [open, setOpen] = useState(false)
  const text = run.rival ? `I took your JOASE test ${run.test} and solved ${run.solved} of 3. Open Interview, then “With a friend”, and type this code to see who won: ${run.code}` : `I solved ${run.solved} of 3 in ${run.track === 'sql' ? 'SQL ' : ''}test ${run.test} of JOASE. Can you beat me? Open Interview, then “With a friend”, and type this code: ${run.code}. JOASE is free: https://navneshwar.github.io/joase/`
  if (!open) return <div><button onClick={() => setOpen(true)}>{run.rival ? 'Send the result back' : 'Challenge a friend'}</button></div>
  return (
    <div className="challenge"><p>{run.rival ? 'Send this back to your friend. When they type the code, they see the result too.' : 'Send this to a friend. They get the same questions and see who won.'}</p>
      <textarea readOnly rows={5} value={text} aria-label="Message for your friend" onFocus={e => e.target.select()} />
      <div className="row"><button className="main" onClick={() => navigator.clipboard.writeText(text).then(() => say('cheer', 'Copied. Paste it into a message.'), () => say(null, 'Mark the text and copy it yourself.'))}>Copy the message</button></div>
    </div>
  )
}

interface Papers { total: number; best: Record<string, number> }

export function Interview({ tests: first, go, say }: { tests?: boolean; go: Go; say: Say }) {
  const [page, setPage] = useState<'tests' | 'free' | 'friend'>(first ? 'tests' : localStorage.getItem('joase.interview') === 'free' ? 'free' : 'tests'), [code, setCode] = useState(''), [papers, setPapers] = useState<Papers | null>(null), [clock, setClock] = useState(75), [chosen, setChosen] = useState(0)
  const [track, setTrack] = useTrack(), [level, setLevel] = useState<(typeof LEVELS)[number][0]>('mixed'), [count, setCount] = useState(2), [minutes, setMinutes] = useState(45)
  const [runs, setRuns] = useState<InterviewRun[] | null>(null), [busy, setBusy] = useState(false)
  const load = () => api<InterviewRun[]>('/interviews').then(setRuns).catch(e => say(null, e.message))
  useEffect(() => { load() }, [])
  const live = runs?.find(r => !r.finished)
  useEffect(() => { let current = true; api<Papers>(`/tests?track=${track}`).then(p => { if (current) setPapers(p) }).catch(e => say(null, e.message)); return () => { current = false } }, [track, runs])
  const turn = (p: 'tests' | 'free' | 'friend') => { localStorage.setItem('joase.interview', p); setPage(p) }
  const begin = async (test: number) => {
    if (busy) return
    setBusy(true)
    try { await api('/interviews', 'POST', { track, test, minutes: clock }); await load(); say('point', `Test ${test}. Read all three questions first, then begin with the easy one.`) } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  const numbers = Array.from({ length: papers?.total ?? 0 }, (_, i) => i + 1), next = numbers.find(n => papers!.best[n] === undefined), pick = chosen && chosen <= numbers.length ? chosen : next ?? 1, full = Object.values(papers?.best ?? {}).filter(n => n === 3).length
  const start = async () => {
    setBusy(true)
    try { await api('/interviews', 'POST', { track, level, count, minutes }); await load(); say('point', 'Read the question twice before you type. Good luck.') } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  const accept = async (e: FormEvent) => {
    e.preventDefault()
    setBusy(true)
    try { const r = await api<InterviewRun>('/interviews', 'POST', { code }); setCode(''); await load(); if (r.verdict) say(r.verdict === 'won' ? 'combo' : 'think', `You have taken this test already, so here is the result. ${VERDICT[r.verdict]}`); else say('point', 'The same three questions, the same time. Show what you can do.') } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  const finish = async (id: number) => {
    try { const r = await api<InterviewRun>(`/interviews/${id}/finish`, 'POST'); await load(); if (r.verdict) return say(r.verdict === 'won' ? 'combo' : r.verdict === 'draw' ? 'cheer' : 'think', VERDICT[r.verdict]); say(r.solved === r.problems.length ? 'combo' : r.solved ? 'cheer' : 'think', r.solved === r.problems.length ? 'All solved. You are ready.' : `You solved ${r.solved} of ${r.problems.length}. Look at the open ones now, while you remember them.`) } catch (e) { say(null, (e as Error).message) }
  }
  return (
    <div className="page">
      <h1>{live ? live.test ? `Test ${live.test}` : 'Practice interview' : 'Tests and interviews'}</h1>
      {!live && runs && <div className="row"><Switch label="Kind" value={page} options={[['tests', 'Tests'], ['free', 'Free interview'], ['friend', 'With a friend']]} onChange={turn} /></div>}
      {!live && runs && papers && page === 'tests' && (
        <section className="sheet">
          <p>Each test has one easy, one medium and one hard question. No hints, an empty editor, and a clock. All {papers.total} tests together hold every {track === 'sql' ? 'SQL' : 'Python'} interview question of JOASE.</p>
          <div className="row filters">
            <Switch<Track> label="Language" value={track} options={TRACKS} onChange={t => { setTrack(t); setChosen(0) }} />
            <label>Time <select value={clock} onChange={e => setClock(Number(e.target.value))}>{[45, 60, 75, 90, 120].map(n => <option key={n} value={n}>{n} minutes</option>)}</select></label>
          </div>
          <div className="row"><button className="main" disabled={busy} onClick={() => begin(pick)}>Start test {pick}</button><span className="soft">{Object.keys(papers.best).length} taken, {full} with all three solved</span></div>
          <ul className="papers" aria-label="All tests">{numbers.map(n => { const b = papers.best[n]; return <li key={n}><button disabled={busy} className={b === 3 ? 'full' : b !== undefined ? 'some' : ''} aria-pressed={n === pick} aria-label={`Test ${n}${b === undefined ? '' : `, best result ${b} of 3`}`} onClick={() => setChosen(n)}>{n}<small>{b === undefined ? 'new' : `${b} of 3`}</small></button></li> })}</ul>
        </section>
      )}
      {!live && runs && page === 'free' && (
        <section className="sheet">
          <p>You get questions you have not solved, a clock, and no hints. The topic stays hidden, as in a real interview.</p>
          <div className="row filters">
            <Switch<Track> label="Language" value={track} options={TRACKS} onChange={setTrack} />
            <Switch label="Level" value={level} options={LEVELS} onChange={setLevel} />
          </div>
          <div className="row filters">
            <label>Questions <select value={count} onChange={e => setCount(Number(e.target.value))}>{[1, 2, 3, 4].map(n => <option key={n}>{n}</option>)}</select></label>
            <label>Time <select value={minutes} onChange={e => setMinutes(Number(e.target.value))}>{[15, 30, 45, 60, 90, 120].map(n => <option key={n} value={n}>{n} minutes</option>)}</select></label>
            <button className="main" disabled={busy} onClick={start}>Start the interview</button>
          </div>
        </section>
      )}
      {!live && runs && page === 'friend' && (
        <section className="sheet">
          <h2>Did a friend challenge you?</h2>
          <p>Type the code. You get the same three questions and the same time. At the end JOASE says who won. If you have taken this test already, you see the result at once.</p>
          <form className="row filters" onSubmit={accept}>
            <label>Code of your friend <input className="search code" value={code} onChange={e => setCode(e.target.value)} placeholder="ABCDE-FGHJK-MNPQR" autoCapitalize="characters" autoComplete="off" spellCheck={false} required /></label>
            <button className="main" disabled={busy}>Accept the challenge</button>
          </form>
          <h2>Do you want to challenge somebody?</h2>
          <p>Take any test first. When it is finished, open it below and press “Challenge a friend”. It works without internet and without accounts: the code holds only the number of the test and your three times.</p>
          <div><button onClick={() => turn('tests')}>Choose a test</button></div>
        </section>
      )}
      {live && (
        <section className="sheet">
          <div className="row"><Clock ends={live.ends} done={() => finish(live.id)} /><span className="soft">left of {live.minutes} minutes</span></div>
          {live.rival && <p>Your friend solved {live.rival.filter(m => m !== null).length} of 3.</p>}
          <ul className="problems">{live.problems.map(p => <li key={p.id}><button onClick={() => go({ screen: 'solve', problem: p.id, review: true, interview: { id: live.id, ends: live.ends } })}><span>{p.title}</span><small>{LEVEL[p.difficulty]}</small><small className={`status ${p.minute ? 'solved' : ''}`}>{p.minute ? `Solved in minute ${p.minute}` : p.tries ? `${p.tries} tries` : 'Open'}</small></button></li>)}</ul>
          <div><button onClick={() => finish(live.id)}>Finish now</button></div>
        </section>
      )}
      {runs && runs.some(r => r.finished) && <h2>Earlier tests and interviews</h2>}
      {runs?.filter(r => r.finished).map(r => (
        <details key={r.id} className="sheet"><summary>{new Date(r.at).toLocaleDateString(undefined, { day: 'numeric', month: 'long' })}{r.test && `, ${r.track === 'sql' ? 'SQL ' : ''}test ${r.test}`}: {r.solved} of {r.problems.length} solved, {r.minutes} minutes{r.verdict && `, ${r.verdict} against a friend`}</summary>
          {r.rival && r.verdict && <Duel run={r} />}
          {r.code && <Challenge run={r} say={say} />}
          <ul className="problems">{r.problems.map(p => <li key={p.id}><button onClick={() => go({ screen: 'solve', problem: p.id, review: false })}><span>{p.title}</span><small>{LEVEL[p.difficulty]}</small><small className={`status ${p.minute ? 'solved' : ''}`}>{p.minute ? `Minute ${p.minute}` : 'Not solved'}</small></button>{p.code && <details><summary>What you wrote</summary><pre><code>{p.code}</code></pre></details>}</li>)}</ul>
        </details>
      ))}
    </div>
  )
}
