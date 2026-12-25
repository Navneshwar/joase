import { useEffect, useMemo, useState } from 'react'
import { api, type State, type Topic, type Trace } from '../api'
import type { Go, Say } from '../App'
import { campsOf } from '../camps'
import { Editor } from '../Editor'
import { Prose } from '../Prose'
import { Replay } from '../Replay'
import { bench } from '../three/bench'
import { WorldView } from '../three/WorldView'

const LEVEL: Record<string, string> = { easy: 'Easy', medium: 'Medium', hard: 'Hard' }
const WORD = { new: 'New', tried: 'Tried', solved: 'Solved', due: 'Due for review' }

export function Practice({ state, topic: first, go, say, still }: { state: State; topic?: string; go: Go; say: Say; still: boolean }) {
  const camps = useMemo(() => campsOf(state), [state]), world = useMemo(() => bench(camps), [camps])
  const [picked, setPicked] = useState(first ?? state.current_topic), camp = camps.find(c => c.id === picked)!
  const [topic, setTopic] = useState<Topic | null>(null), [reading, setReading] = useState(false)
  const [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null)

  useEffect(() => {
    let current = true
    setTopic(null); setTrace(null); setReading(false)
    if (camp.available) api<Topic>(`/topics/${picked}`).then(t => { if (current) setTopic(t) }).catch(e => say(null, e.message))
    return () => { current = false }
  }, [picked])

  if (reading && topic) return (
    <div className="lesson">
      <article>
        <button className="plain" onClick={() => setReading(false)}>Back to the bench</button>
        <h1>{topic.title}</h1>
        {topic.lesson.map(s => <section key={s.heading}><h2>{s.heading}</h2><Prose text={s.body} /></section>)}
        <button className="main" onClick={() => setReading(false)}>Go to the problems</button>
      </article>
      <aside>
        <h2>See it move</h2>
        <Editor key={topic.id} code={topic.demo.code} line={line} label="Example code" />
        {trace
          ? <Replay trace={trace} still={still} quality={state.settings.quality} onLine={setLine} />
          : <button className="main" onClick={() => api<Trace>('/trace', 'POST', topic.demo).then(setTrace).catch(e => say(null, e.message))}>Play the example</button>}
      </aside>
    </div>
  )
  return (
    <>
      <WorldView world={world} label="Practice bench: one toy per topic" selected={picked} onSelect={setPicked} still={still} quality={state.settings.quality} shift={[-0.03, 0.02]} />
      <section className="card tall">
        <h1>{camp.title}</h1>
        {!camp.available && <p>This topic has no lessons yet.</p>}
        {topic && (
          <>
            <button className="main" onClick={() => { setReading(true); say('point', 'Read this, then play the example beside it.') }}>Read the lesson</button>
            <ul className="problems">
              {topic.problems.map(p => (
                <li key={p.id}><button onClick={() => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })}>
                  <span>{p.title}</span><small>{LEVEL[p.difficulty]}</small><small className={`status ${p.status}`}>{WORD[p.status]}</small>
                </button></li>
              ))}
            </ul>
          </>
        )}
      </section>
    </>
  )
}
