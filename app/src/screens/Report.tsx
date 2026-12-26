import { useEffect, useState } from 'react'
import { api } from '../api'
import type { Go, Place, Say } from '../App'
import { download } from '../download'
import { LEVEL } from '../ProblemList'

interface Card {
  level: number; levels: number; name: string; about: string; sure: boolean; runs: number; questions: number; strong: string[]; day: string; days: number
  next: { name: string; needs: { title: string; have: number; need: number }[] } | null
  skills: { id: string; title: string; value: number | null; of: number; about: string }[]
  /** The last seven days, and the seven before. */
  week: { solved: number; days: number }[]
  times: { level: string; minutes: number; aim: number; of: number }[]
  topics: { id: string; title: string; solved: number; total: number; passed: number | null; runs: number }[]
  steps: { title: string; why: string; button: string; place: Place }[]
}

const words = (r: Card) => [
  `JOASE report, ${r.day}`, '', `Level ${r.level} of ${r.levels}: ${r.name}. ${r.about}`, `Based on ${r.questions} questions and ${r.runs} full test runs.`, '',
  ...(r.next ? [`What is missing for “${r.next.name}”:`, ...r.next.needs.map(n => `- ${n.title}: ${n.have} of ${n.need}`), ''] : []),
  'What to work on next:', ...r.steps.map((s, i) => `${i + 1}. ${s.title}. ${s.why}`), '',
  'Skills:', ...r.skills.map(s => `- ${s.title}: ${s.value === null ? 'no numbers yet' : `${s.value}% of ${s.of}`}`), '',
  ...(r.times.length ? ['Usual time until solved:', ...r.times.map(t => `- ${LEVEL[t.level]}: ${t.minutes} minutes (aim ${t.aim}, from ${t.of})`), ''] : []),
  'Topics:', ...r.topics.map(t => `- ${t.title}: ${t.solved} of ${t.total} solved${t.passed === null ? '' : `, ${t.passed}% of runs passed`}`),
].join('\r\n')

export function Report({ go, say }: { go: Go; say: Say }) {
  const [r, setR] = useState<Card | null>(null)
  useEffect(() => { api<Card>('/report').then(setR).catch(e => say(null, e.message)) }, [])
  if (!r) return <p className="loading">Counting.</p>
  const save = () => {
    download(words(r), 'text/plain', `joase-report-${r.day}.txt`)
    say('cheer', `Your report is in your Downloads folder, as joase-report-${r.day}.txt.`)
  }
  return (
    <div className="page">
      <h1>My report</h1>
      <section className="sheet level">
        <span className="soft">Level {r.level} of {r.levels}</span><strong>{r.name}</strong><p>{r.about}</p>
        <div className="stairs" aria-hidden="true">{Array.from({ length: r.levels }, (_, i) => <i key={i} className={i < r.level ? 'on' : ''} />)}</div>
        <p className="soft">Based on {r.questions} {r.questions === 1 ? 'question' : 'questions'} and {r.runs} full test {r.runs === 1 ? 'run' : 'runs'}.{!r.sure && ' That is not much yet, so take it as a first impression.'} This is JOASE’s own scale. No company uses it.</p>
        <p><strong>This week:</strong> {r.week[0].solved} solved or reviewed on {r.week[0].days} {r.week[0].days === 1 ? 'day' : 'days'}{r.week[1].days > 0 && <>, last week {r.week[1].solved} on {r.week[1].days} {r.week[1].days === 1 ? 'day' : 'days'}</>}.</p>
        {r.strong.length > 0 && <p><strong>You are good at:</strong> {r.strong.join(', ')}.</p>}
      </section>
      <section className="sheet">
        <h2>What to improve next</h2>
        {r.steps.length ? <ol className="steps">{r.steps.map(s => <li key={s.title}><div><strong>{s.title}</strong><p>{s.why}</p></div><button onClick={() => go(s.place)}>{s.button}</button></li>)}</ol> : <p>Nothing stands out. Keep going with the next test.</p>}
      </section>
      {r.next && <section className="sheet">
        <h2>Your way to “{r.next.name}”</h2>
        <ul className="needs">{r.next.needs.map(n => <li key={n.title}><span>{n.title}</span><span className="meter"><i className="good" style={{ width: `${Math.min(100, (n.have / n.need) * 100)}%` }} /></span><span>{n.have >= n.need ? `${n.have} ✓` : `${n.have} of ${n.need}`}</span></li>)}</ul>
      </section>}
      <section className="sheet">
        <h2>Skills</h2>
        <ul className="needs">{r.skills.map(s => <li key={s.id}><span>{s.title}<br /><small className="soft">{s.about}</small></span><span className="meter"><i style={{ width: `${s.value ?? 0}%` }} /></span><span>{s.value === null ? 'no numbers' : `${s.value}% of ${s.of}`}</span></li>)}</ul>
      </section>
      {r.times.length > 0 && <section className="sheet">
        <h2>Usual time until solved</h2>
        <ul className="needs">{r.times.map(t => <li key={t.level}><span>{LEVEL[t.level]} <small className="soft">from {t.of}</small></span><span className="meter"><i style={{ width: `${Math.min(100, (t.minutes / (t.aim * 2)) * 100)}%`, background: t.minutes > t.aim ? '#c8402f' : undefined }} /></span><span>{t.minutes} min</span></li>)}</ul>
        <p className="soft">Good aims are 15, 30 and 45 minutes for easy, medium and hard. Only the time in which you really worked is counted.</p>
      </section>}
      {r.topics.length > 0 && <section className="sheet">
        <h2>Topics you have tried</h2>
        <ul className="needs">{r.topics.map(t => <li key={t.id}><button className="plain" onClick={() => go({ screen: 'practice', topic: t.id })}>{t.title}</button><span className="meter"><i style={{ width: `${t.passed ?? 0}%` }} /></span><span>{t.passed === null ? `${t.solved} solved` : `${t.passed}% passed`}</span></li>)}</ul>
        <p className="soft">The bar shows how many of your full test runs passed.</p>
      </section>}
      <div><button onClick={save}>Save this report</button></div>
    </div>
  )
}
