import * as T from 'three'
import type { Camp } from '../camps'
import { ball, BLUE, box, glide, GREEN, litScene, mat, mesh, NAVY, RED, rod, WHITE, YELLOW, type Vec, type World } from './kit'

const palette = [RED, YELLOW, BLUE, GREEN]
const wheel = (x: number) => { const w = mesh(new T.CylinderGeometry(0.22, 0.22, 1.05, 20), mat(NAVY), x, 0.22, 0); w.rotation.x = Math.PI / 2; return w }
const arrow = (x: number, y: number) => { const c = mesh(new T.ConeGeometry(0.3, 0.6, 24), mat(RED), x, y, 0); c.rotation.x = Math.PI; return c }
function network(nodes: Vec[], links: [number, number][], stick: string, size: number, colors: string[]) {
  return [...links.map(([a, b]) => rod(nodes[a], nodes[b], 0.08, stick)), ...nodes.map((n, i) => ball(size, colors[i % colors.length], ...n))]
}

/** Each topic is a toy that looks like the thing it teaches. */
const toys: Record<string, { at: [number, number]; make: () => T.Object3D[] }> = {
  arrays: { at: [-5, 6.6], make: () => [box(5, 0.25, 1.2, WHITE, 0, 0.13, 0), ...[0, 1, 2, 3, 4].map(i => box(0.8, 0.8, 0.8, palette[i % 4], -1.9 + i * 0.95, 0.66, 0))] },
  stack: { at: [4.6, 0], make: () => [0, 1, 2, 3, 4].map(i => mesh(new T.CylinderGeometry(1.05 - i * 0.12, 1.05 - i * 0.12, 0.4, 40), mat(palette[i % 4]), 0, 0.2 + i * 0.42, 0)) },
  'linked-list': { at: [0, 0], make: () => [...[0, 1, 2].flatMap(i => [box(1.15, 0.8, 0.9, palette[i], -1.7 + i * 1.7, 0.6, 0), wheel(-2.05 + i * 1.7), wheel(-1.35 + i * 1.7)]), ...[0, 1].map(i => rod([-1.1 + i * 1.7, 0.5, 0], [-0.6 + i * 1.7, 0.5, 0], 0.08, NAVY))] },
  'two-pointers': { at: [5.4, 6.6], make: () => [box(3.9, 0.25, 1, WHITE, 0, 0.13, 0), ...[0, 1, 2, 3].map(i => box(0.75, 0.75, 0.75, i % 3 ? WHITE : YELLOW, -1.35 + i * 0.9, 0.64, 0)), arrow(-1.35, 1.55), arrow(1.35, 1.55)] },
  trees: { at: [-5.6, -6.6], make: () => network([[0, 3.2, 0], [-1.2, 1.9, 0], [1.2, 1.9, 0], [-1.8, 0.45, 0], [-0.6, 0.45, 0], [0.6, 0.45, 0], [1.8, 0.45, 0]], [[0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [2, 6]], WHITE, 0.45, [RED, YELLOW, YELLOW, BLUE, BLUE, BLUE, BLUE]) },
  heap: { at: [-1, -6.6], make: () => [0, 1, 2, 3].flatMap(r => Array.from({ length: 4 - r }, (_, i) => box(0.85, 0.85, 0.85, palette[r], (i - (3 - r) / 2) * 0.92, 0.43 + r * 0.88, 0))) },
  graphs: { at: [3.6, -6.6], make: () => network([[-1.4, 0.5, 0.6], [0, 0.5, -1], [1.5, 0.5, 0.4], [0.2, 2.2, 0.1], [-0.9, 1.7, -0.7]], [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 2], [1, 3]], NAVY, 0.42, palette) },
  'binary-search': { at: [-5.4, 0], make: () => [0, 1, 2, 3, 4, 5, 6].map(i => box(0.42, 0.6 + i * 0.35, 1, i === 3 ? YELLOW : BLUE, -1.5 + i * 0.5, 0.3 + i * 0.175, 0)) },
  'dynamic-programming': { at: [13.8, -6.6], make: () => [0, 1, 2].flatMap(r => [0, 1, 2].map(c => box(0.8, 0.2 + (r + c) * 0.28, 0.8, [WHITE, YELLOW, GREEN][Math.min(r, c)], (c - 1) * 0.88, 0.1 + (r + c) * 0.14, (r - 1) * 0.88))) },
  hashing: { at: [0.4, 6.6], make: () => [box(3.4, 2.3, 1, WHITE, 0, 1.15, 0), ...[0, 1, 2, 3, 4, 5].flatMap(i => { const x = (i % 3 - 1) * 1.05, y = 0.62 + Math.floor(i / 3) * 1.05, out = i === 4 ? 0.45 : 0.1; return [box(0.92, 0.88, 0.7, palette[i % 4], x, y, 0.25 + out), ball(0.09, NAVY, x, y, 0.65 + out)] })] },
  'sliding-window': { at: [10.8, 6.6], make: () => [...[0, 1, 2, 3, 4].map(i => box(0.75, 0.75, 0.75, i > 0 && i < 4 ? BLUE : WHITE, -1.8 + i * 0.9, 0.42, 0)), rod([-1.4, 0.05, 0.6], [1.4, 0.05, 0.6], 0.09, RED), rod([-1.4, 1.25, 0.6], [1.4, 1.25, 0.6], 0.09, RED), rod([-1.4, 0.05, 0.6], [-1.4, 1.25, 0.6], 0.09, RED), rod([1.4, 0.05, 0.6], [1.4, 1.25, 0.6], 0.09, RED)] },
  greedy: { at: [8.4, 0], make: () => [5, 3, 1].flatMap((n, i) => Array.from({ length: n }, (_, k) => mesh(new T.CylinderGeometry(0.62 - i * 0.1, 0.62 - i * 0.1, 0.24, 36), mat(i ? '#d99a1c' : YELLOW), (i - 1) * 1.3, 0.13 + k * 0.27, 0))) },
  others: { at: [12.2, 0], make: () => [box(2.6, 1.1, 1.3, RED, 0, 0.55, 0), box(2.7, 0.2, 1.4, NAVY, 0, 1.15, 0), rod([-0.6, 1.25, 0], [-0.6, 1.8, 0], 0.09, NAVY), rod([0.6, 1.25, 0], [0.6, 1.8, 0], 0.09, NAVY), rod([-0.6, 1.8, 0], [0.6, 1.8, 0], 0.11, YELLOW)] },
  // SQL: tables are boards with rows, so the seven toys belong together at a glance.
  'sql-select': { at: [-4.6, 6], make: () => [box(3.6, 0.2, 3, WHITE, 0, 0.1, 0), ...[0, 1, 2, 3].map(i => box(3.1, i === 1 ? 0.7 : 0.25, 0.5, i === 1 ? YELLOW : BLUE, 0, i === 1 ? 0.55 : 0.32, -1.05 + i * 0.7))] },
  'sql-aggregate': { at: [2.4, 6], make: () => [[-1.3, 3, RED], [0, 5, YELLOW], [1.3, 2, GREEN]].flatMap(([x, n, c]) => Array.from({ length: n as number }, (_, i) => box(1, 0.42, 1, c as string, x as number, 0.22 + i * 0.46, 0))) },
  'sql-joins': { at: [9.4, 6], make: () => [box(1.7, 0.2, 2.6, WHITE, -1.5, 0.1, 0), box(1.7, 0.2, 2.6, WHITE, 1.5, 0.1, 0), ...[-0.8, 0, 0.8].flatMap((z, i) => [box(1.3, 0.35, 0.5, palette[i], -1.5, 0.36, z), box(1.3, 0.35, 0.5, palette[i], 1.5, 0.36, z), rod([-0.85, 0.4, z], [0.85, 0.4, z], 0.07, NAVY)])] },
  'sql-subqueries': { at: [-5.6, -0.8], make: () => [box(3.4, 1, 3, BLUE, 0, 0.5, 0), box(2.4, 0.9, 2.1, YELLOW, 0, 1.4, 0), box(1.4, 0.8, 1.2, RED, 0, 2.2, 0)] },
  'sql-windows': { at: [1, -0.8], make: () => [...[0, 1, 2, 3, 4].map(i => box(0.7, 0.5 + i * 0.4, 1, i > 0 && i < 4 ? GREEN : WHITE, -1.7 + i * 0.85, 0.25 + i * 0.2, 0)), rod([-1.3, 0.1, 0.7], [-1.3, 2.4, 0.7], 0.08, RED), rod([1.3, 0.1, 0.7], [1.3, 2.4, 0.7], 0.08, RED), rod([-1.3, 2.4, 0.7], [1.3, 2.4, 0.7], 0.08, RED), rod([-1.3, 0.1, 0.7], [1.3, 0.1, 0.7], 0.08, RED)] },
  'sql-dates-text': { at: [7.6, -0.8], make: () => [box(3, 0.4, 0.6, RED, 0, 2.6, 0), ...[0, 1, 2].flatMap(r => [0, 1, 2, 3].map(c => box(0.62, 0.6, 0.35, r === 1 && c === 2 ? YELLOW : WHITE, -1.05 + c * 0.7, 0.4 + r * 0.7, 0)))] },
  'sql-analytics': { at: [13.4, -0.8], make: () => [box(3.4, 0.2, 1.4, WHITE, 0, 0.1, 0), ...[1, 1.7, 1.2, 2.4].map((h, i) => box(0.55, h, 0.7, palette[i], -1.2 + i * 0.8, 0.2 + h / 2, 0)), rod([-1.2, 1.7, 0.6], [0.4, 2.2, 0.6], 0.06, NAVY), rod([0.4, 2.2, 0.6], [1.2, 3, 0.6], 0.06, NAVY)] },
  backtracking: { at: [7.6, -6.6], make: () => [box(3.4, 0.2, 2.6, WHITE, 0, 0.1, 0), ...([[-1.6, 0, 0.15, 2.6], [1.6, 0, 0.15, 2.6], [0.3, -1.2, 2.7, 0.15], [-0.3, 1.2, 2.7, 0.15], [-0.7, -0.3, 0.15, 1.7], [0.2, 0.3, 0.15, 1.7], [0.9, -0.2, 1.3, 0.15]] as const).map(([x, z, w, d]) => box(w, 0.7, d, GREEN, x, 0.5, z)), ball(0.22, RED, -1.15, 0.42, 0.7)] },
}

export function bench(camps: Camp[]): World {
  const scene = litScene('#ffffff', '#9fc0cc', '#fff4dd', 2.4)
  const floor = mesh(new T.CircleGeometry(60, 48), mat('#c5dce5', { roughness: 1 }))
  floor.rotation.x = -Math.PI / 2
  scene.add(floor)
  const items = camps.map(camp => {
    const { at: [x, z], make } = toys[camp.id], group = new T.Group()
    group.add(...make())
    if (!camp.available) group.traverse(o => { if (o instanceof T.Mesh) o.material.color.lerp(new T.Color('#c9d8de'), 0.72) })
    const height = new T.Box3().setFromObject(group).max.y + 0.5
    group.position.set(x, 0, z)
    scene.add(group)
    return { id: camp.id, label: camp.title, group, height, quiet: !camp.available }
  })
  return {
    scene, eye: [1.4, 25, 34], look: [4, 0, 0.8], items,
    tick(dt, hover, selected) {
      for (const { id, group } of items) group.position.y += ((id === hover || id === selected ? 0.7 : 0) - group.position.y) * glide(dt)
    },
  }
}
