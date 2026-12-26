import { useEffect, useMemo, useState } from 'react'
import { api, type State, type Topic, type Trace } from '../api'
import type { Go, Say } from '../App'
import { campsOf, nextCamp, useTrack } from '../camps'
import { Editor } from '../Editor'
import { ProblemList, Switch, TRACKS } from '../ProblemList'
import { Prose } from '../Prose'
import { Replay } from '../Replay'
import { Strip, useSmall } from '../phone/small'
import { bench } from '../three/bench'
import { WorldView } from '../three/WorldView'

export function Practice({ state, topic: first, go, say, still }: { state: State; topic?: string; go: Go; say: Say; still: boolean }) {
  const [track, setTrack] = useTrack(state.topics.find(t => t.id === first)?.track)
  const camps = useMemo(() => campsOf(state, track), [state, track]), world = useMemo(() => bench(camps), [camps])
  const [picked, setPicked] = useState(first ?? nextCamp(camps)), camp = camps.find(c => c.id === picked) ?? camps[0]
  const small = useSmall()
  const [topic, setTopic] = useState<Topic | null>(null), [reading, setReading] = useState(false)
  const [trace, setTrace] = useState<Trace | null>(null), [line, setLine] = useState<number | null>(null)

  useEffect(() => {
    let current = true
    setTopic(null); setTrace(null); setReading(false)
    api<Topic>(`/topics/${camp.id}`).then(t => { if (current) setTopic(t) }).catch(e => say(null, e.message))
    return () => { current = false }
  }, [camp.id])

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
        <Editor key={topic.id} code={topic.demo.code} line={line} label="Example code" lang={track} />
        {trace
          ? <Replay trace={trace} still={still} quality={state.settings.quality} onLine={setLine} />
          : <button className="main" onClick={() => api<Trace>('/trace', 'POST', topic.demo).then(setTrace).catch(e => say(null, e.message))}>Play the example</button>}
      </aside>
    </div>
  )
  const known = topic?.problems.filter(p => p.asked) ?? [], extra = topic?.problems.filter(p => !p.asked) ?? []
  const open = (p: { id: string; status: string }) => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })
  return (
    <>
      <WorldView world={world} label="Practice bench: one toy per topic" selected={camp.id} onSelect={setPicked} still={still} quality={state.settings.quality} shift={[-0.05, 0.02]} />
      {small && <Strip label="Topics" items={camps.map(c => ({ id: c.id, title: c.title, note: `${c.solved}/${c.total}` }))} value={camp.id} onPick={setPicked} />}
      <section className="card tall">
        <Switch label="Language" value={track} options={TRACKS} onChange={t => { setTrack(t); setPicked(nextCamp(campsOf(state, t))) }} />
        <h1>{camp.title}</h1>
        {topic && (
          <>
            <button className="main" onClick={() => { setReading(true); say('point', 'Read this, then play the example beside it.') }}>Read the lesson</button>
            <ProblemList rows={known} open={open} />
            {extra.length > 0 && <details><summary>Extra practice from CSES</summary><ProblemList rows={extra} open={open} /></details>}
          </>
        )}
      </section>
    </>
  )
}
