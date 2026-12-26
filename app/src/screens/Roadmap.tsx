import { useEffect, useMemo, useState } from 'react'
import type { State } from '../api'
import type { Go } from '../App'
import { campsOf, nextCamp, useTrack } from '../camps'
import { Switch, TRACKS } from '../ProblemList'
import { Strip, useSmall } from '../phone/small'
import { mountain } from '../three/mountain'
import { WorldView } from '../three/WorldView'

let arrived = false

export function Roadmap({ state, go, still }: { state: State; go: Go; still: boolean }) {
  const [track, setTrack] = useTrack(), camps = useMemo(() => campsOf(state, track), [state, track]), world = useMemo(() => mountain(camps, nextCamp(camps)), [camps])
  const [picked, setPicked] = useState(nextCamp(camps)), camp = camps.find(c => c.id === picked) ?? camps[0]
  const next = state.next[track], small = useSmall()
  const [arrive] = useState(!arrived)
  useEffect(() => { arrived = true }, [])
  const all = camps.reduce((n, c) => n + c.total, 0), done = camps.reduce((n, c) => n + c.solved, 0)
  return (
    <>
      <WorldView arrive={arrive} world={world} label="Roadmap: a mountain with one camp per topic" selected={camp.id} onSelect={setPicked} still={still} quality={state.settings.quality} shift={[0.02, 0.02]} />
      {small && <Strip label="Camps" items={camps.map(c => ({ id: c.id, title: c.title, note: `${c.solved}/${c.total}` }))} value={camp.id} onPick={setPicked} />}
      <section className="card">
        <Switch label="Language" value={track} options={TRACKS} onChange={t => { setTrack(t); setPicked(nextCamp(campsOf(state, t))) }} />
        <h1>{camp.title}</h1>
        <p>{camp.gold ? 'This camp is yours.' : `Solve ${Math.ceil(camp.total * 0.75) - camp.solved} more to take this camp.`} {camp.solved} of {camp.total} solved.</p>
        <p className="soft">{track === 'sql' ? 'SQL' : 'Python'}: {done} of {all} solved.</p>
        <p className="goal"><progress max={state.settings.goal} value={Math.min(state.today.solved, state.settings.goal)} aria-label="Solved today" /> {state.today.solved >= state.settings.goal ? 'Goal reached' : `${state.today.solved} of ${state.settings.goal}`} today{state.today.streak > 1 && `, ${state.today.streak} days in a row`}</p>
        {next && <div className="next"><small>{next.begun ? 'You began this one' : 'Next question for you'}</small><button onClick={() => go({ screen: 'solve', problem: next.id, review: false })}>{next.title}</button></div>}
        {state.reminder && <p className="remind">{state.reminder}</p>}
        <div className="row"><button className="main" onClick={() => go({ screen: 'today' })}>Start today’s practice</button><button onClick={() => go({ screen: 'practice', topic: camp.id })}>This topic</button><button onClick={() => go({ screen: 'report' })}>My report</button></div>
        {state.due.length > 0 && (
          <>
            <h2>Due for review</h2>
            <ul className="due">{state.due.slice(0, 3).map(p => <li key={p.id}><button onClick={() => go({ screen: 'solve', problem: p.id, review: true })}>{p.title}</button></li>)}</ul>
            {state.due.length > 3 && <p className="soft">and {state.due.length - 3} more after these</p>}
          </>
        )}
      </section>
    </>
  )
}
