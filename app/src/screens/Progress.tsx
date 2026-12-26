import { useEffect, useState } from 'react'
import { api, type Overview, type State } from '../api'
import type { Go, Say } from '../App'
import { LEVEL } from '../ProblemList'

const DAY = 86_400_000

export function Progress({ state, go, say }: { state: State; go: Go; say: Say }) {
  const [p, setP] = useState<Overview | null>(null)
  useEffect(() => { api<Overview>('/progress').then(setP).catch(e => say(null, e.message)) }, [])
  if (!p) return null
  const end = new Date(`${p.end}T12:00:00`), weekday = (end.getDay() + 6) % 7, first = end.getTime() - (25 * 7 + weekday) * DAY
  const days = Array.from({ length: 25 * 7 + weekday + 1 }, (_, i) => { const d = new Date(first + i * DAY); return { day: `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`, date: d } })
  const heat = (n: number) => (n === 0 ? 0 : n < 2 ? 1 : n < 4 ? 2 : 3)
  return (
    <div className="progress">
      <dl className="facts">
        <div><dt>Days in a row</dt><dd>{p.streak}</dd></div>
        <div><dt>Solved today</dt><dd>{p.today.solved} of {state.settings.goal}</dd></div>
        {p.levels.map(l => <div key={l.level}><dt>{LEVEL[l.level]}</dt><dd>{l.solved} <small>of {l.total}</small></dd></div>)}
        {p.quiz.asked > 0 && <div><dt>Quiz</dt><dd>{Math.round((p.quiz.right / p.quiz.asked) * 100)}% <small>of {p.quiz.asked}</small></dd></div>}
        {p.interviews > 0 && <div><dt>Interviews</dt><dd>{p.interviews}</dd></div>}
      </dl>
      <h2>The last half year</h2>
      <div className="heat" role="img" aria-label={`You practised on ${Object.keys(p.days).length} days in the last half year`}>{days.map(d => { const n = p.days[d.day]; return <i key={d.day} className={`h${heat(n?.solved ?? 0)}${n ? ' some' : ''}`} title={`${d.date.toLocaleDateString(undefined, { day: 'numeric', month: 'long' })}: ${n?.solved ?? 0} solved, ${n?.runs ?? 0} runs`} /> })}</div>
      <p className="soft">One column is a week. A brighter square means more problems solved, a ring means you tried.</p>
      {p.weak.length > 0 && <><h2>Worth another look</h2><ul className="links">{p.weak.map(w => <li key={w.id}><button className="plain" onClick={() => go({ screen: 'learn', method: w.id })}>{w.title}</button> <span className="soft">{w.open === 1 ? '1 open problem' : `${w.open} open problems`}</span></li>)}</ul></>}
      <h2>Topics</h2>
      <ul className="bars">{state.topics.map(t => <li key={t.id}><span>{t.title}</span><progress max={t.total} value={t.solved} aria-label={t.title} /><small>{t.solved} of {t.total}</small></li>)}</ul>
    </div>
  )
}
