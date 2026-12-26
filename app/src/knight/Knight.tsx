import { useEffect, useRef, useState } from 'react'
import * as T from 'three'
import type { Move, Settings } from '../api'
import { free } from '../three/kit'
import type { KnightRig } from './rig'
import { toyKnight } from './toy'

export interface Act { move: Move | null; text: string; id: number }

export function Knight({ act, settings, still, small }: { act: Act; settings: Settings; still: boolean; small: boolean }) {
  const host = useRef<HTMLDivElement>(null), rig = useRef<KnightRig | null>(null)
  const hidden = settings.knight_size === 'hidden'
  // On a phone his words cover the page, so they leave again once there was time to read them. A tap closes or repeats them.
  const [quiet, setQuiet] = useState(false)
  useEffect(() => {
    setQuiet(!act.text)
    if (!small || act.text.length > 160) return
    const t = setTimeout(() => setQuiet(true), 2500 + act.text.length * 60)
    return () => clearTimeout(t)
  }, [act, small])

  useEffect(() => {
    if (hidden) return
    const el = host.current!
    let renderer: T.WebGLRenderer
    try { renderer = new T.WebGLRenderer({ antialias: true, alpha: true }) } catch { return }
    renderer.setPixelRatio(settings.quality === 'high' ? Math.min(devicePixelRatio, 2) : 1)
    el.append(renderer.domElement)
    // shortcut: each choice is a simple version of that knight, until the realistic models are added to public/knights.
    const knight = rig.current = toyKnight(still, settings.knight)
    const resize = () => {
      renderer.setSize(el.clientWidth || 1, el.clientHeight || 1)
      knight.cam.aspect = (el.clientWidth || 1) / (el.clientHeight || 1)
      knight.cam.updateProjectionMatrix()
    }
    const watch = new ResizeObserver(resize)
    watch.observe(el)
    let last = performance.now()
    renderer.setAnimationLoop(now => {
      const dt = Math.min((now - last) / 1000, 0.1)
      if (small && now - last < 30) return // half the pictures, half the battery
      last = now
      if (document.hidden) return
      knight.update(dt)
      renderer.render(knight.scene, knight.cam)
    })
    return () => { renderer.setAnimationLoop(null); watch.disconnect(); free(knight.scene); renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove(); rig.current = null }
  }, [hidden, still, settings.quality, settings.knight, small])

  useEffect(() => { if (act.move) rig.current?.play(act.move) }, [act])

  return (
    <section className={`knight ${settings.knight_size}`} aria-label="Your knight">
      <p className={`bubble${act.text.length > 260 ? ' long' : ''}${quiet ? ' quiet' : ''}`} role="status" onClick={small ? () => setQuiet(true) : undefined}>{act.text}</p>
      {small && <button className="say-again" onClick={() => setQuiet(q => !q)}>{quiet ? 'Say it again' : 'Close his words'}</button>}
      {!hidden && <div className="figure" ref={host} aria-hidden="true" />}
    </section>
  )
}
