import * as T from 'three'
import type { Mistake } from '../api'
import { box, glide, litScene, mat, mesh, type World } from './kit'

function stencil() {
  const canvas = document.createElement('canvas')
  canvas.width = 256; canvas.height = 256
  const c = canvas.getContext('2d')!
  c.fillStyle = '#c8402f'; c.fillRect(0, 0, 256, 256)
  c.strokeStyle = '#8f2a1f'; c.lineWidth = 22; c.strokeRect(0, 0, 256, 256)
  c.fillStyle = '#ffe9d6'; c.font = '800 92px "Gabarito Variable", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'
  c.fillText('BUG', 128, 134)
  const texture = new T.CanvasTexture(canvas)
  texture.colorSpace = T.SRGBColorSpace
  return texture
}

/** The journal: one stack of crates per kind of mistake. More repeats, taller stack. Getting rarer, top crate cut open. */
export function storeroom(mistakes: Mistake[]): World {
  const scene = litScene('#8fa6d8', '#141d33', '#ffd89a', 3.2)
  const floor = mesh(new T.CircleGeometry(60, 48), mat('#2b3b5e', { roughness: 0.95 }))
  floor.rotation.x = -Math.PI / 2
  scene.add(floor)
  const wood = mat('#ffffff', { map: stencil(), roughness: 0.8 }), half = new T.BoxGeometry(0.72, 1.5, 1.5), whole = new T.BoxGeometry(1.5, 1.5, 1.5)
  const perRow = 4
  const items = mistakes.map((m, i) => {
    const group = new T.Group(), tall = Math.min(m.count, 5), row = Math.floor(i / perRow), across = Math.min(perRow, mistakes.length - row * perRow)
    group.add(box(2, 0.2, 2, '#6d5236', 0, 0.1, 0))
    for (let k = 0; k < tall; k++) {
      const y = 0.95 + k * 1.52, turn = Math.sin(i * 7 + k * 3) * 0.12
      if (m.improving && k === tall - 1) for (const side of [-1, 1]) { const h = mesh(half, wood, side * 0.52, y, 0); h.rotation.z = -side * 0.2; group.add(h) }
      else { const crate = mesh(whole, wood, 0, y, 0); crate.rotation.y = turn; group.add(crate) }
    }
    group.position.set((i % perRow - (across - 1) / 2) * 3.9 + 1.5, 0, row * 4.2 - 1.5)
    scene.add(group)
    return { id: m.type, label: `${m.title}, ${m.count}`, group, height: 0.5 + tall * 1.52 }
  })
  return {
    scene, eye: [1, 12, 29], look: [1.5, 2, 0], items,
    tick(dt, hover, selected) {
      for (const { id, group } of items) group.scale.setScalar(group.scale.x + ((id === selected ? 1.12 : id === hover ? 1.06 : 1) - group.scale.x) * glide(dt))
    },
  }
}
