import { useEffect, useMemo, useState } from 'react'
import type { Trace, Value } from './api'
import { stage } from './three/stage'
import { WorldView } from './three/WorldView'

const show = (v: Value) => (Array.isArray(v.v) ? `[${v.v.join(', ')}]` : v.v)

interface Props { trace: Trace; still: boolean; quality: 'low' | 'high'; paused?: boolean; onLine: (line: number | null) => void }

export function Replay({ trace, still, quality, paused, onLine }: Props) {
  const world = useMemo(stage, []), [at, setAt] = useState(0), [playing, setPlaying] = useState(false)
  const step = trace.steps[at], end = trace.steps.length - 1
  useEffect(() => { setAt(0); setPlaying(!still && trace.steps.length > 1) }, [trace, still])
  useEffect(() => { world.show(step ?? null); onLine(step?.line ?? null) }, [step, world])
  useEffect(() => () => onLine(null), [])
  useEffect(() => {
    if (!playing) return
    if (at >= end) return setPlaying(false)
    const timer = setTimeout(() => setAt(at + 1), 750)
    return () => clearTimeout(timer)
  }, [playing, at, end])

  const drawn = new Set(step?.pointers.map(p => p.name))
  const others = Object.entries(step?.vars ?? {}).filter(([name, v]) => !drawn.has(name) && (v.t === 'scalar' || v.t === 'other'))
  return (
    <div className="replay">
      <WorldView world={world} label="Your code, step by step" still={still} quality={quality} paused={paused} />
      <dl className="vars">{others.map(([name, v]) => <div key={name}><dt>{name}</dt><dd>{show(v)}</dd></div>)}</dl>
      <div className="controls">
        <button onClick={() => { setPlaying(false); setAt(Math.max(0, at - 1)) }} disabled={at <= 0}>Back</button>
        <button onClick={() => { if (at >= end) setAt(0); setPlaying(!playing) }} disabled={end < 1}>{playing ? 'Pause' : 'Play'}</button>
        <button onClick={() => { setPlaying(false); setAt(Math.min(end, at + 1)) }} disabled={at >= end}>Step</button>
        <input type="range" aria-label="Step" min={0} max={Math.max(0, end)} value={at} onChange={e => { setPlaying(false); setAt(Number(e.target.value)) }} />
        <span>{end < 0 ? 'No steps' : `${at + 1} of ${end + 1}`}</span>
      </div>
      <p className="note">
        {at >= end && (trace.error ? `Stopped: ${trace.error}` : trace.result ? `Returned ${show(trace.result)}` : '')}
        {trace.truncated && at >= end && ' The replay stops here because the code took too many steps.'} {world.note}
      </p>
    </div>
  )
}
