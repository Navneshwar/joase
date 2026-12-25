import * as T from 'three'
import type { Camp } from '../camps'
import { ball, glide, litScene, mat, mesh, RED, rod, type World } from './kit'

const height = (x: number, z: number) =>
  Math.max(0, 9.5 - Math.hypot(x, z) * 1.12) + Math.sin(x * 1.9 + z * 0.7) * 0.32 + Math.cos(z * 2.1 - x * 0.6) * 0.32
function trail(u: number) {
  const angle = 0.12 + Math.sin(u * 14.2) * (0.62 + u * 0.75), r = 9.6 * (1 - u) ** 0.86 + 0.15, x = Math.sin(angle) * r, z = Math.cos(angle) * r
  return new T.Vector3(x, height(x, z) + 0.12, z)
}

/** The roadmap: one camp per topic, and the gold trail is the learner's progress. */
export function mountain(camps: Camp[], current: string): World {
  const scene = litScene('#ffe3d2', '#3f6f77', '#ffd0a8', 3)
  scene.fog = new T.Fog('#f3b9a2', 26, 60)
  const land = new T.PlaneGeometry(70, 70, 110, 110).rotateX(-Math.PI / 2).toNonIndexed(), p = land.attributes.position, colors: number[] = []
  for (let i = 0; i < p.count; i++) p.setY(i, height(p.getX(i), p.getZ(i)))
  for (let i = 0; i < p.count; i += 3) {
    const y = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3, c = new T.Color(y > 7 ? '#f4fafa' : y > 4.2 ? '#6f8f9a' : y > 1.2 ? '#2f7472' : '#235f60')
    for (let k = 0; k < 3; k++) colors.push(c.r, c.g, c.b)
  }
  land.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
  land.computeVertexNormals()
  scene.add(mesh(land, new T.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.95 })))

  const last = camps.length - 1, dots = 220
  for (let i = 0; i < dots; i++) {
    const leg = Math.min(last - 1, Math.floor((i / dots) * last)), within = (i / dots) * last - leg
    const dot = ball(0.075, within < camps[leg].progress ? '#ffcf5a' : '#eaf3f1')
    dot.position.copy(trail(i / (dots - 1)))
    scene.add(dot)
  }
  const items = camps.map((camp, i) => {
    const group = new T.Group(), m = mat(camp.id === current ? RED : camp.gold ? '#ffcf5a' : camp.available ? '#f7fafc' : '#9db3b5', { flatShading: true })
    group.position.copy(trail(i / last))
    group.add(mesh(new T.ConeGeometry(0.5, 0.8, 4), m, 0, 0.4, 0), rod([0.5, 0, 0], [0.5, 1.5, 0], 0.03, '#17343b'), mesh(new T.BoxGeometry(0.55, 0.34, 0.04), m, 0.8, 1.32, 0))
    scene.add(group)
    return { id: camp.id, label: camp.title, group, height: 1.9, quiet: !camp.available }
  })
  return {
    scene, eye: [4, 11, 28], look: [1, 4.7, 0], items,
    tick(dt, hover, selected) {
      for (const { id, group } of items) group.scale.setScalar(group.scale.x + ((id === hover || id === selected ? 1.2 : 0.8) - group.scale.x) * glide(dt))
    },
  }
}
