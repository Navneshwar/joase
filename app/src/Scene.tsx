import { useEffect, useMemo } from 'react'
import type { Step } from './api'
import { stage } from './three/stage'
import { WorldView } from './three/WorldView'

/** The same step in 3D. It shows rows, piles and pointers. */
export default function Scene({ step, still, quality, paused }: { step: Step; still: boolean; quality: 'low' | 'high'; paused?: boolean }) {
  const world = useMemo(stage, [])
  useEffect(() => { world.show(step) }, [step, world])
  const drawn = new Set(step.pointers.map(p => p.name)), others = Object.entries(step.vars).filter(([name, v]) => !drawn.has(name) && (v.t === 'scalar' || v.t === 'other'))
  return (
    <>
      <WorldView world={world} label="Your code, step by step" still={still} quality={quality} paused={paused} />
      <dl className="vars">{others.map(([name, v]) => <div key={name}><dt>{name}</dt><dd>{String(v.v)}</dd></div>)}</dl>
    </>
  )
}
