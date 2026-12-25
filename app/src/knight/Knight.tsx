import { useEffect, useRef } from 'react'
import * as T from 'three'
import type { Move, Settings } from '../api'
import { free } from '../three/kit'
import type { KnightRig } from './rig'
import { toyKnight } from './toy'

export interface Act { move: Move | null; text: string; id: number }

export function Knight({ act, settings, still }: { act: Act; settings: Settings; still: boolean }) {
  const host = useRef<HTMLDivElement>(null), rig = useRef<KnightRig | null>(null)
  const hidden = settings.knight_size === 'hidden'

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
      last = now
      if (document.hidden) return
      knight.update(dt)
      renderer.render(knight.scene, knight.cam)
    })
    return () => { renderer.setAnimationLoop(null); watch.disconnect(); free(knight.scene); renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove(); rig.current = null }
  }, [hidden, still, settings.quality, settings.knight])

  useEffect(() => { if (act.move) rig.current?.play(act.move) }, [act])

  return (
    <section className={`knight ${settings.knight_size}`} aria-label="Your knight">
      <p className="bubble" role="status">{act.text}</p>
      {!hidden && <div className="figure" ref={host} aria-hidden="true" />}
    </section>
  )
}
