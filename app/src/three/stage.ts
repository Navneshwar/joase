import * as T from 'three'
import type { Step } from '../api'
import { free, glide, litScene, mat, mesh, type Item, type World } from './kit'

const MAX_BLOCKS = 14, GAP = 1.7, POINTERS = ['#ffb02e', '#4cd3e0', '#ff7a6b', '#8fe3c0']

function face(text: string) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const c = canvas.getContext('2d')!
  c.fillStyle = '#fff'; c.fillRect(0, 0, 128, 128)
  c.fillStyle = '#2a1533'; c.textAlign = 'center'; c.textBaseline = 'middle'
  const shown = text.length > 6 ? `${text.slice(0, 5)}…` : text
  c.font = `800 ${Math.min(80, 150 / Math.max(1, shown.length) + 14)}px "Gabarito Variable", sans-serif`
  c.fillText(shown, 64, 68)
  const texture = new T.CanvasTexture(canvas)
  texture.colorSpace = T.SRGBColorSpace
  return texture
}

export interface Stage extends World { show(step: Step | null): void; note: string }

/** Draws one step of the learner's own code: lists as rows, stacks as piles, index variables as cones. */
export function stage(): Stage {
  const scene = litScene('#d9c2ff', '#2a1533', '#fff0d8', 2.6)
  const floor = mesh(new T.CylinderGeometry(13, 13.4, 0.5, 72), mat('#5a3878', { roughness: 0.7 }), 0, -0.25, 0)
  const props = new T.Group()
  scene.add(floor, props)
  let zoom = 1
  const faces = new Map<string, T.CanvasTexture>(), blocks = new Map<string, T.Mesh<T.BoxGeometry, T.MeshStandardMaterial>>()
  const cones = new Map<string, T.Object3D>(), names = new Map<string, T.Object3D>(), home = new Map<T.Object3D, T.Vector3>(), items: Item[] = [], cube = new T.BoxGeometry(1.5, 1.5, 1.5)
  const colorOf = new Map<string, string>()
  const world: Stage = {
    scene, eye: [0, 11, 23], look: [0, 1.6, 0], items, note: '',
    show(step) {
      items.length = 0
      const used = new Set<T.Texture>()
      const seenBlocks = new Set<string>(), seenCones = new Set<string>()
      const rows = step ? Object.entries(step.vars).filter(([, v]) => v.t === 'list' || v.t === 'stack').slice(0, 3) : []
      let long = false
      const lists = rows.filter(([, v]) => v.t === 'list'), stacks = rows.filter(([, v]) => v.t === 'stack')
      const place = (key: string, text: string, target: T.Vector3) => {
        seenBlocks.add(key)
        let b = blocks.get(key)
        if (!b) {
          b = new T.Mesh(cube, mat('#cdb4ee'))
          b.castShadow = b.receiveShadow = true
          b.position.copy(target).add(new T.Vector3(0, 2.5, 0))
          blocks.set(key, b); props.add(b)
        }
        if (!faces.has(text)) faces.set(text, face(text))
        b.material.map = faces.get(text)!
        used.add(b.material.map)
        b.material.needsUpdate = true
        home.set(b, target)
        return b
      }
      const seenNames = new Set<string>()
      const title = (name: string, at: T.Vector3) => {
        seenNames.add(name)
        let o = names.get(name)
        if (!o) { o = new T.Object3D(); o.position.copy(at); names.set(name, o); props.add(o) }
        home.set(o, at)
        items.push({ id: `#${name}`, label: name, group: o, height: 0, quiet: true })
      }
      const pointed = new Set(step?.pointers.map(p => `${p.list}:${p.index}`))
      lists.forEach(([name, value], row) => {
        const all = value.v as string[], z = (row - (lists.length - 1) / 2) * 4.8
        // A long list is shown as a window around its pointers.
        const focus = step!.pointers.filter(p => p.list === name).map(p => p.index), from = all.length <= MAX_BLOCKS ? 0 : Math.max(0, Math.min(all.length - MAX_BLOCKS, Math.min(...(focus.length ? focus : [0])) - 2))
        if (all.length > MAX_BLOCKS) long = true
        const shown = all.slice(from, from + MAX_BLOCKS), x = (i: number) => (i - from - (shown.length - 1) / 2) * GAP
        title(name, new T.Vector3(x(from) - 1.9, 0.4, z))
        shown.forEach((text, k) => {
          const hot = pointed.has(`${name}:${from + k}`)
          place(`${name}:${from + k}`, text, new T.Vector3(x(from + k), hot ? 1.1 : 0.75, z)).material.color.set(hot ? '#ffe0a3' : '#cdb4ee')
        })
        step!.pointers.filter(p => p.list === name).forEach(p => {
          // A pointer one or two places outside the list is worth seeing: that is the bug.
          if (p.index < from - 2 || p.index > from + shown.length + 1) return
          const key = `${name}>${p.name}`
          seenCones.add(key)
          if (!colorOf.has(p.name)) colorOf.set(p.name, POINTERS[colorOf.size % POINTERS.length])
          const same = step!.pointers.filter(q => q.list === name && q.index === p.index), shift = (same.indexOf(p) - (same.length - 1) / 2) * 0.8
          const target = new T.Vector3(x(p.index) + shift, 2.6, z)
          let cone = cones.get(key)
          if (!cone) {
            const tip = mesh(new T.ConeGeometry(0.4, 0.85, 28), mat(colorOf.get(p.name)!))
            tip.rotation.x = Math.PI
            cone = new T.Group().add(tip)
            cone.position.copy(target)
            cones.set(key, cone); props.add(cone)
          }
          home.set(cone, target)
          items.push({ id: key, label: `${p.name} = ${p.index}`, group: cone, height: 0.7 })
        })
      })
      stacks.forEach(([name, value], k) => {
        const all = value.v as string[], from = Math.max(0, all.length - 6), x = lists.length ? 9.5 - k * 2.4 : (k - (stacks.length - 1) / 2) * 3
        if (from) long = true
        title(name, new T.Vector3(x, -0.6, (lists.length ? 3.4 : 0) + 1.6))
        all.slice(from).forEach((text, i) => place(`${name}:${from + i}`, text, new T.Vector3(x, 0.75 + i * 1.55, lists.length ? 3.4 : 0)).material.color.set(from + i === all.length - 1 ? '#8fe3c0' : '#cdb4ee'))
      })
      // Short lists fill the stage, long ones shrink to fit it.
      const widest = Math.max(1, ...lists.map(([, v]) => Math.min(v.v.length, MAX_BLOCKS) + 2)) * GAP + (lists.length && stacks.length ? 8 : 0)
      zoom = Math.min(lists.length > 1 || stacks.length ? 1.15 : 1.9, 20 / widest)
      // Nothing in a row or pile: show the numbers themselves.
      if (step && !rows.length) {
        const single = Object.entries(step.vars).filter(([, v]) => v.t === 'scalar').slice(0, 5)
        single.forEach(([name, v], i) => {
          const b = place(`=${name}`, v.v as string, new T.Vector3((i - (single.length - 1) / 2) * 3, 0.75, 0))
          b.material.color.set('#cdb4ee')
          items.push({ id: `=${name}`, label: name, group: b, height: 1.2 })
        })
        zoom = 1.3
      }
      world.note = long ? 'Long lists are shortened to the part in use.' : ''
      for (const [map, seen] of [[blocks, seenBlocks], [cones, seenCones], [names, seenNames]] as [Map<string, T.Object3D>, Set<string>][])
        for (const [key, o] of map) if (!seen.has(key)) { props.remove(o); home.delete(o); if (o instanceof T.Mesh) o.material.dispose(); else free(o); map.delete(key) }
      if (faces.size > 200) for (const [text, texture] of faces) if (!used.has(texture)) { texture.dispose(); faces.delete(text) }
    },
    tick(dt) { props.scale.setScalar(props.scale.x + (zoom - props.scale.x) * glide(dt)); for (const [o, target] of home) o.position.lerp(target, glide(dt)) },
  }
  return world
}
