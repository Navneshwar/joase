import { useEffect, useRef } from 'react'
import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { free, type World } from './kit'

interface Props {
  world: World; label: string; selected?: string | null; onSelect?: (id: string) => void
  arrive?: boolean; still: boolean; quality: 'low' | 'high'; paused?: boolean; shift?: [number, number]
}

/** Shows a 3D world. Labels are real buttons, so everything in it works from the keyboard. */
export function WorldView({ world, label, selected = null, onSelect, arrive = false, still, quality, paused = false, shift = [0, 0] }: Props) {
  const host = useRef<HTMLDivElement>(null), live = useRef({ selected, onSelect, still, paused, shift })
  live.current = { selected, onSelect, still, paused, shift }

  useEffect(() => {
    const el = host.current!, tags = new Map<string, HTMLButtonElement>()
    let renderer: T.WebGLRenderer
    try { renderer = new T.WebGLRenderer({ // Some phone graphics drivers mix up two smoothed pictures on one page, and the knight is the other one.
      antialias: quality === 'high' && !el.closest('.small'), alpha: true }) } catch {
      // No 3D on this PC: the same choices, as a plain list.
      el.dataset.failed = 'true'
      const plain = world.items.filter(() => live.current.onSelect).map(item => Object.assign(document.createElement('button'), { type: 'button', className: 'tag', textContent: item.label, onclick: () => live.current.onSelect?.(item.id) }))
      el.append(...plain)
      return () => plain.forEach(b => b.remove())
    }
    renderer.setPixelRatio(quality === 'high' ? Math.min(devicePixelRatio, 2) : 1)
    renderer.shadowMap.enabled = quality === 'high' && !el.closest('.small')
    renderer.shadowMap.type = T.PCFShadowMap
    el.prepend(renderer.domElement)
    const camera = new T.PerspectiveCamera(35, 1, 0.1, 200), controls = new OrbitControls(camera, renderer.domElement)
    camera.position.set(...world.eye)
    controls.target.set(...world.look)
    Object.assign(controls, { enableDamping: true, enablePan: false, maxPolarAngle: 1.45, minDistance: 10, maxDistance: 45 })

    const resize = () => {
      const w = el.clientWidth || 1, h = el.clientHeight || 1, phone = !!el.closest('.small'), [dx, dy] = phone ? [0, 0] : live.current.shift
      renderer.setSize(w, h)
      camera.aspect = w / h
      // In a small window, move the scene clear of the card on the left.
      const small = !phone && w < 1250 && !!live.current.onSelect
      camera.fov = w / h < 1.3 ? 52 : small ? 44 : 35
      camera.setViewOffset(w, h, (small ? dx - 0.1 : dx) * w, dy * h, w, h)
      camera.updateProjectionMatrix()
    }
    const watch = new ResizeObserver(resize)
    watch.observe(el)

    let hover: string | null = null, down = [0, 0]
    const ray = new T.Raycaster()
    const hit = (e: PointerEvent) => {
      const b = renderer.domElement.getBoundingClientRect()
      ray.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2), camera)
      const found = ray.intersectObjects(world.items.map(i => i.group), true)[0]
      return world.items.find(i => { let o: T.Object3D | null = found?.object ?? null; while (o && o !== i.group) o = o.parent; return !!o })?.id ?? null
    }
    const move = (e: PointerEvent) => { if (!live.current.onSelect) return; hover = hit(e); renderer.domElement.style.cursor = hover ? 'pointer' : 'grab' }
    const press = (e: PointerEvent) => { flown = 1; down = [e.clientX, e.clientY] }
    const lift = (e: PointerEvent) => { const id = Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5 ? hit(e) : null; if (id) live.current.onSelect?.(id) }
    renderer.domElement.addEventListener('pointermove', move)
    renderer.domElement.addEventListener('pointerdown', press)
    renderer.domElement.addEventListener('pointerup', lift)

    // One opening move, the first time only: come in from far away.
    const home = camera.position.clone(), far = home.clone().multiplyScalar(1.5).add(new T.Vector3(-9, 7, 0))
    let flown = arrive && !live.current.still ? 0 : 1
    if (flown < 1) camera.position.copy(far)
    const spot = new T.Vector3(), size = new T.Vector3()
    let last = performance.now()
    renderer.setAnimationLoop(now => {
      const dt = Math.min((now - last) / 1000, 0.1), { selected, onSelect, still, paused } = live.current
      last = now
      if (paused || document.hidden) return
      if (flown < 1) { flown = Math.min(1, flown + dt / 1.8); camera.position.lerpVectors(far, home, 1 - (1 - flown) ** 3) }
      controls.update()
      world.tick(still ? 10 : dt, hover, selected)
      renderer.render(world.scene, camera)
      const taken: [number, number, number, number][] = []
      for (const [id, tag] of tags) if (!world.items.some(i => i.id === id)) { tag.remove(); tags.delete(id) }
      for (const item of world.items) {
        let tag = tags.get(item.id)
        if (!tag) {
          tag = document.createElement('button')
          tag.type = 'button'
          tag.className = item.quiet ? 'tag quiet' : 'tag'
          tag.onclick = () => live.current.onSelect?.(item.id)
          tag.onfocus = () => { hover = item.id }
          tag.onblur = () => { hover = null }
          tag.disabled = !onSelect
          tags.set(item.id, tag); el.append(tag)
        }
        if (tag.textContent !== item.label) tag.textContent = item.label
        tag.setAttribute('aria-pressed', String(item.id === selected))
        item.group.getWorldPosition(spot)
        spot.y += item.height * item.group.getWorldScale(size).y
        spot.project(camera)
        const x = ((spot.x + 1) / 2) * el.clientWidth, half = (item.label.length * 8 + 26) / 2
        let y = ((1 - spot.y) / 2) * el.clientHeight
        // Two labels in one place: the later one moves above the earlier one.
        for (const [a, b, top, foot] of taken) if (!item.quiet && x - half < b && x + half > a && y - 28 < foot && y > top) y = top - 2
        taken.push([x - half, x + half, y - 28, y])
        tag.style.transform = `translate(${x}px, ${y}px) translate(-50%, -100%)`
      }
    })
    return () => {
      renderer.setAnimationLoop(null)
      watch.disconnect(); controls.dispose(); renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove()
      for (const tag of tags.values()) tag.remove()
    }
  }, [world, quality])
  useEffect(() => () => free(world.scene), [world])

  return <div className="world" ref={host} role="group" aria-label={label} />
}
