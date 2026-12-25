import { useEffect, useMemo, useState } from 'react'
import type { State } from '../api'
import type { Go } from '../App'
import { campsOf } from '../camps'
import { mountain } from '../three/mountain'
import { WorldView } from '../three/WorldView'

let arrived = false

export function Roadmap({ state, go, still }: { state: State; go: Go; still: boolean }) {
  const camps = useMemo(() => campsOf(state), [state]), world = useMemo(() => mountain(camps, state.current_topic), [camps])
  const [picked, setPicked] = useState(state.current_topic), camp = camps.find(c => c.id === picked) ?? camps[0]
  const [arrive] = useState(!arrived)
  useEffect(() => { arrived = true }, [])
  const all = camps.reduce((n, c) => n + c.total, 0), done = camps.reduce((n, c) => n + c.solved, 0)
  return (
    <>
      <WorldView arrive={arrive} world={world} label="Roadmap: a mountain with one camp per topic" selected={camp.id} onSelect={setPicked} still={still} quality={state.settings.quality} shift={[0.02, 0.02]} />
      <section className="card">
        <h1>{camp.title}</h1>
        {camp.available
          ? <p>{camp.gold ? 'This camp is yours.' : `Solve ${Math.ceil(camp.total * 0.75) - camp.solved} more to take this camp.`} {camp.solved} of {camp.total} solved.</p>
          : <p>This topic has no lessons yet.</p>}
        <p className="soft">All topics: {done} of {all} solved.</p>
        {state.reminder && <p className="remind">{state.reminder}</p>}
        <div className="row">{camp.available && <button className="main" onClick={() => go({ screen: 'practice', topic: camp.id })}>Go to this topic</button>}</div>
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
