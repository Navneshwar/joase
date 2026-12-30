import { useEffect, useState } from 'react'
import { api, type Settings, type State, type StudyList } from '../api'
import type { Go, Place, Say } from '../App'
import { useTrack } from '../camps'
import { Switch, TRACKS } from '../ProblemList'
import { Rescue } from './Rescue'

interface Step { id: string; title: string; why: string; done: boolean; button: string; minutes: number; place: Place }
interface Pace { list: string | null; total: number; left: number | null; days: number | null; need: number | null; goal: number; finish: string | null }
interface Plan { day: string; steps: Step[]; plan: Pace | null; minutes: number }

const long = (day: string) => new Date(`${day}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' })

/** One sentence about the pace, and a button if it has to change. */
function words(p: Pace) {
  const when = p.days === null ? '' : p.days > 1 ? `Your interview is in ${p.days} days. ` : p.days === 1 ? 'Your interview is tomorrow. ' : p.days === 0 ? 'Your interview is today. Good luck! ' : 'Your interview date is over. Set a new one below when you have it. '
  if (!p.list) return when
  if (!p.left) return `${when}You have solved all of ${p.list}.`
  const rest = `${p.left} of ${p.total} questions of ${p.list} are left. `
  if (p.need !== null && p.need > p.goal) return `${when}${rest}With ${p.goal} a day you would not finish in time.${p.need > 8 ? ' All of it will not fit, so take the easy and medium ones first.' : ''}`
  return `${when}${rest}With ${p.goal} a day you finish on ${long(p.finish!)}.`
}

export function Today({ state, go, say, change }: { state: State; go: Go; say: Say; change: (part: Partial<Settings>) => void }) {
  const [track, setTrack] = useTrack(), [plan, setPlan] = useState<Plan | null>(null), [lists, setLists] = useState<StudyList[]>([])
  const { goal, exam, focus } = state.settings
  useEffect(() => { api<StudyList[]>('/lists').then(setLists).catch(() => {}) }, [])
  // The settings are saved first, then the plan is worked out again.
  useEffect(() => {
    let current = true
    const t = setTimeout(() => api<Plan>(`/today?track=${track}`).then(p => { if (current) setPlan(p) }).catch(e => { if (current) say(null, e.message) }), plan ? 300 : 0)
    return () => { current = false; clearTimeout(t) }
  }, [track, goal, exam, focus])
  if (!plan) return <p className="loading">Planning your day.</p>
  const next = plan.steps.find(s => !s.done), p = plan.plan
  const open = (s: Step) => go(s.place.screen === 'solve' ? { ...s.place, from: 'today' } : s.place)
  return (
    <div className="page">
      <h1>{next ? 'Today' : 'Done for today'}</h1>
      {next ? <p>{plan.minutes ? `About ${plan.minutes} minutes. ` : ''}One step after the other. Stop whenever you like, it waits for you.</p> : <p>Everything is done. Rest is part of learning, so close the book. If you still want more, <button className="plain" onClick={() => go({ screen: 'interview', tests: true })}>take a test</button>.</p>}
      <div className="row"><Switch label="Language" value={track} options={TRACKS} onChange={setTrack} />{next && <button className="main" onClick={() => open(next)}>{plan.steps.some(s => s.done) ? 'Next' : 'Start'}: {next.title.toLowerCase().startsWith('solve') ? next.button : next.title}</button>}{state.today.streak > 1 && <span className="soft">{state.today.streak} days in a row</span>}</div>
      <section className="sheet">
        <ol className="steps day">{plan.steps.map(s => <li key={s.id} className={s.done ? 'done' : ''}><div><strong>{s.title}</strong><p>{s.why}</p></div>{s.done ? <span>Done ✓</span> : <button onClick={() => open(s)}>{s.button}</button>}</li>)}</ol>
      </section>
      <section className="sheet">
        <h2>Your plan</h2>
        {p && <p>{words(p)}</p>}
        {p?.need != null && p.need > goal && p.need <= 8 && <div><button onClick={() => change({ goal: p.need! })}>Do {p.need} a day instead</button></div>}
        <div className="row filters">
          <label>Interview or exam on <input type="date" value={exam} onChange={e => change({ exam: e.target.value })} /></label>
          <label>Study list <select value={focus} onChange={e => change({ focus: e.target.value })}><option value="">No list, follow the roadmap</option>{lists.map(l => <option key={l.id} value={l.id}>{l.title}</option>)}</select></label>
          <label>Questions a day <select value={goal} onChange={e => change({ goal: Number(e.target.value) })}>{[...new Set([1, 2, 3, 4, 5, 6, 7, 8, 10, goal])].sort((a, b) => a - b).map(n => <option key={n}>{n}</option>)}</select></label>
        </div>
        {!p && <p className="soft">With a date and a list, JOASE works out how many questions a day you need.</p>}
      </section>
      <Rescue track={track} go={go} say={say} />
    </div>
  )
}
