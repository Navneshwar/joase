import { useState } from 'react'
import { api, type Track } from '../api'
import type { Go, Place, Say } from '../App'

interface Step { title: string; why: string; minutes: number; at: number; button: string; place: Place | null; done?: boolean }
interface Plan { from: number; minutes: number; steps: Step[] }

const KEY = 'joase.rescue', TIMES = [[30, '30 minutes'], [45, '45 minutes'], [60, '1 hour'], [90, '1½ hours'], [120, '2 hours'], [180, '3 hours'], [240, '4 hours']] as const
const clock = (ms: number) => new Date(ms).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
/** The plan that is running, also after a look at another page. */
function running(): Plan | null {
  try { const p = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Plan | null; return p && Date.now() < p.from + p.minutes * 60_000 ? p : null } catch { return null }
}

/** The interview is very soon: a timetable for exactly the time that is left. */
export function Rescue({ track, go, say }: { track: Track; go: Go; say: Say }) {
  const [plan, set] = useState(running), [minutes, setMinutes] = useState(120), [busy, setBusy] = useState(false)
  const keep = (p: Plan | null) => { if (p) localStorage.setItem(KEY, JSON.stringify(p)); else localStorage.removeItem(KEY); set(p) }
  const make = async () => {
    setBusy(true)
    try { keep({ from: Date.now(), minutes, steps: await api<Step[]>(`/rescue?minutes=${minutes}&track=${track}`) }); say('point', 'Do not panic. One step after the other, and look at the clock.') } catch (e) { say(null, (e as Error).message) } finally { setBusy(false) }
  }
  const tick = (i: number) => keep({ ...plan!, steps: plan!.steps.map((s, k) => k === i ? { ...s, done: !s.done } : s) })
  if (!plan) return (
    <section className="sheet">
      <h2>Is your interview today?</h2>
      <p>Say how much time is left, and get a timetable that uses exactly this time: your own mistakes, the methods that come up most, and a calm end.</p>
      <div className="row filters">
        <label>Time left <select value={minutes} onChange={e => setMinutes(Number(e.target.value))}>{TIMES.map(([n, name]) => <option key={n} value={n}>{name}</option>)}</select></label>
        <button disabled={busy} onClick={make}>Make a rescue plan</button>
      </div>
    </section>
  )
  const now = Date.now()
  return (
    <section className="sheet" aria-label="Rescue plan">
      <h2>Your interview is at {clock(plan.from + plan.minutes * 60_000)}</h2>
      <ol className="steps day rescue">{plan.steps.map((s, i) => {
        const from = plan.from + s.at * 60_000, live = now >= from && now < from + s.minutes * 60_000
        return (
          <li key={i} className={s.done ? 'done' : ''} aria-current={live ? 'step' : undefined}>
            <div><strong><time>{clock(from)}</time> {s.title}</strong><p>{s.why}</p><label><input type="checkbox" checked={!!s.done} onChange={() => tick(i)} /> Done, {s.minutes} minutes</label></div>
            {s.place && <button onClick={() => go(s.place!.screen === 'solve' ? { ...s.place, from: 'today' } : s.place!)}>{s.button}</button>}
          </li>
        )
      })}</ol>
      <div><button className="plain" onClick={() => keep(null)}>Put this plan away</button></div>
    </section>
  )
}
