import { lazy, Suspense, useEffect, useState } from 'react'
import type { Stage, Trace, Value } from './api'
import { Drawing } from './Drawing'
import { Rows } from './Tables'

const Scene = lazy(() => import('./Scene'))
const show = (v: Value) => (Array.isArray(v.v) ? `[${v.v.join(', ')}]` : v.v)

interface Props { trace: Trace; still: boolean; quality: 'low' | 'high'; paused?: boolean; onLine: (line: number | null) => void }

function Controls({ at, end, playing, go, play, word }: { at: number; end: number; playing: boolean; go: (at: number) => void; play: () => void; word: string }) {
  return (
    <div className="controls">
      <button onClick={() => go(Math.max(0, at - 1))} disabled={at <= 0}>Back</button>
      <button onClick={play} disabled={end < 1}>{playing ? 'Pause' : 'Play'}</button>
      <button onClick={() => go(Math.min(end, at + 1))} disabled={at >= end}>{word}</button>
      <input type="range" aria-label={word} min={0} max={Math.max(0, end)} value={at} onChange={e => go(Number(e.target.value))} />
      <span>{end < 0 ? 'No steps' : `${at + 1} of ${end + 1}`}</span>
    </div>
  )
}

function usePlay(end: number, still: boolean, pace: number, key: unknown) {
  const [at, setAt] = useState(0), [playing, setPlaying] = useState(false)
  useEffect(() => { setAt(0); setPlaying(!still && end > 0) }, [key, still])
  useEffect(() => {
    if (!playing) return
    if (at >= end) return setPlaying(false)
    const timer = setTimeout(() => setAt(at + 1), pace)
    return () => clearTimeout(timer)
  }, [playing, at, end, pace])
  return { at: Math.min(at, Math.max(0, end)), end, playing, go: (n: number) => { setPlaying(false); setAt(n) }, play: () => { if (at >= end) setAt(0); setPlaying(!playing) } }
}

/** A SQL query, one stage at a time, in the order the database works. */
function Stages({ stages, error, still }: { stages: Stage[]; error: string | null; still: boolean }) {
  const p = usePlay(stages.length - 1, still, 2600, stages), s = stages[p.at]
  return (
    <div className="replay">
      <ol className="d-stages">{stages.map((x, i) => <li key={i}><button aria-current={i === p.at ? 'step' : undefined} onClick={() => p.go(i)}>{x.title.split(':')[0]} <small>{x.total}</small></button></li>)}</ol>
      {s && <div className="drawing"><p><strong>{s.title}</strong> <span className="soft">{s.total === 1 ? '1 row' : `${s.total} rows`}</span></p>{s.sql && p.at < p.end && <pre><code>{s.sql}</code></pre>}<Rows columns={s.columns} rows={s.rows} total={s.total} /></div>}
      <Controls {...p} word="Next" />
      {error && p.at >= p.end && <p className="note">Stopped: {error}</p>}
    </div>
  )
}

function Steps({ trace, still, quality, paused, onLine }: Props) {
  const p = usePlay(trace.steps.length - 1, still, 850, trace), step = trace.steps[p.at]
  const [deep, setDeep] = useState(() => localStorage.getItem('joase.view') === '3d')
  useEffect(() => { onLine(step?.line ?? null) }, [step])
  useEffect(() => () => onLine(null), [])
  const turn = () => { localStorage.setItem('joase.view', deep ? '2d' : '3d'); setDeep(!deep) }
  return (
    <div className="replay">
      {step && (deep ? <Suspense fallback={<div className="drawing" />}><Scene step={step} still={still} quality={quality} paused={paused} /></Suspense> : <Drawing step={step} before={trace.steps[p.at - 1]} shapes={trace.shapes} />)}
      <Controls {...p} word="Step" />
      <p className="note">
        {p.at >= p.end && (trace.error ? `Stopped: ${trace.error} ` : trace.result ? `Returned ${show(trace.result)} ` : '')}
        {trace.truncated && p.at >= p.end && 'The replay stops here because the code took too many steps. '}
        <button className="plain" onClick={turn}>{deep ? 'Show as a flat picture' : 'Show in 3D'}</button>
      </p>
    </div>
  )
}

const ids = new WeakMap<Trace, number>()
let count = 0
/** Every replay gets its own player, so nothing of the one before can move it. */
const idOf = (t: Trace) => { if (!ids.has(t)) ids.set(t, ++count); return ids.get(t) }

export const Replay = (props: Props) => props.trace.stages && !props.trace.steps?.length ? <Stages key={idOf(props.trace)} stages={props.trace.stages} error={props.trace.error} still={props.still} /> : <Steps key={idOf(props.trace)} {...props} />
