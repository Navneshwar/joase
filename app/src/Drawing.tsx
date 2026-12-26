import type { Shape, Step, Value } from './api'

const MOST = 22, COLORS = ['#ffb02e', '#4cd3e0', '#ff8f80', '#8fe3c0', '#c9a6ff']
const color = (name: string, names: string[]) => COLORS[Math.max(0, names.indexOf(name)) % COLORS.length]
const cut = (text: string, n = 9) => (text.length > n ? `${text.slice(0, n - 1)}…` : text)

/** A row of boxes with their places below, and the index variables that point into it. */
export function Row({ name, value, size = value.length, step, before, names }: { name: string; value: string[]; size?: number; step?: Step; before?: string[]; names: string[] }) {
  const pins = step?.pointers.filter(p => p.list === name) ?? [], spots = pins.map(p => p.index < 0 ? p.index + size : p.index), beyond = pins.filter((_, k) => spots[k] >= value.length && spots[k] < size)
  const from = value.length <= MOST ? 0 : Math.max(0, Math.min(value.length - MOST, Math.min(...(spots.length ? spots : [0])) - 3))
  // One place outside the list on each side is worth showing: that is where many bugs are.
  const outside = [...new Set(spots.filter(i => i === -1 || i === size))]
  const cells = [...(from === 0 && outside.includes(-1) ? [-1] : []), ...value.slice(from, from + MOST).map((_, i) => from + i), ...(outside.includes(size) ? [size] : [])]
  return (
    <div className="d-row">{cells.map(i => (
      <div key={i} className={`d-cell${i < 0 || i >= size ? ' out' : before && before[i] !== value[i] ? ' fresh' : ''}${spots.includes(i) ? ' hot' : ''}`}>
        <b title={value[i]}>{value[i] === undefined ? 'none' : cut(value[i])}</b><small>{i}</small>
        {pins.filter((_, k) => spots[k] === i).map(p => <i key={p.name} style={{ background: color(p.name, names) }}>{p.name}</i>)}
      </div>))}
      {value.length === 0 && <p className="d-empty">empty</p>}
      {size > MOST && <p className="d-empty">{size} values{beyond.map(p => `, ${p.name} is at ${p.index < 0 ? p.index + size : p.index}`)}</p>}
    </div>
  )
}

export const Grid = ({ grid, before, rows = [] }: { grid: string[][]; before?: string[][]; rows?: number[] }) => (
  <table className="d-grid"><tbody>{grid.map((row, r) => <tr key={r} className={rows.includes(r) ? 'now' : ''}>{row.map((v, c) => <td key={c} className={before && before[r]?.[c] !== v ? 'fresh' : /^(0|False|'0'|'\.')$/.test(v) ? 'none' : ''}>{cut(v, 5)}</td>)}</tr>)}</tbody></table>
)

/** Trees hang from their first node. Linked lists run from left to right. */
export function Nodes({ shape }: { shape: Shape }) {
  const boxes = new Map(shape.boxes.map(b => [b[0], b])), spot = new Map<number, [number, number]>(), tree = shape.boxes[0]?.length === 4
  const below = new Set(shape.boxes.flatMap(b => b.slice(2) as (number | null)[]).filter(n => n !== null))
  const roots = shape.boxes.filter(b => !below.has(b[0])).map(b => b[0])
  if (!roots.length && shape.boxes.length) roots.push(shape.boxes[0][0])
  let right = 0, deep = 0
  if (tree) {
    const place = (id: number | null | undefined, depth: number) => {
      const b = id === null || id === undefined ? undefined : boxes.get(id)
      if (!b || spot.has(b[0])) return
      spot.set(b[0], [0, 0])
      place(b[2], depth + 1)
      spot.set(b[0], [right++, depth]); deep = Math.max(deep, depth)
      place(b[3], depth + 1)
    }
    roots.forEach(r => place(r, 0))
  } else {
    // Two lists can run into each other, so a shared tail is drawn once.
    roots.forEach((r, row) => { let id: number | null = r, x = 0; while (id !== null && boxes.has(id) && !spot.has(id)) { spot.set(id, [x++, row]); right = Math.max(right, x); id = boxes.get(id)![2] ?? null } deep = Math.max(deep, row) })
  }
  const W = tree ? 46 : 78, H = tree ? 62 : 74, at = (id: number) => { const [x, y] = spot.get(id) ?? [0, 0]; return [x * W + 30, y * H + 34] }
  return (
    <svg className="d-nodes" viewBox={`-18 0 ${Math.max(1, right) * W + 58} ${(deep + 1) * H + 18}`} style={{ maxWidth: Math.max(1, right) * W * 1.5 + 60 }} role="img" aria-label={tree ? 'Tree' : 'Linked list'}>
      <defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 8 4 0 8z" fill="currentColor" /></marker></defs>
      {shape.boxes.flatMap(b => (b.slice(2) as (number | null)[]).map((n, k) => {
        if (n === null || !spot.has(n)) return null
        const [x, y] = at(b[0]), [u, v] = at(n), d = Math.hypot(u - x, v - y) || 1, r = 17
        const curve = !tree && u <= x && v === y // an arrow that runs back to the left
        return <path key={`${b[0]}.${k}`} d={curve ? `M${x} ${y - r} Q${(x + u) / 2} ${y - 46} ${u} ${v - r - 2}` : `M${x + ((u - x) / d) * r} ${y + ((v - y) / d) * r}L${u - ((u - x) / d) * (r + 1)} ${v - ((v - y) / d) * (r + 1)}`} className="d-link" markerEnd={tree ? undefined : 'url(#tip)'} />
      }))}
      {shape.boxes.map(b => {
        const [x, y] = at(b[0]), names = shape.marks[b[0]] ?? []
        return <g key={b[0]} className={names.length ? 'd-node hot' : 'd-node'}><circle cx={x} cy={y} r="17" /><text x={x} y={y + 4.5}>{cut(b[1], 5)}</text>{names.length > 0 && <text className="d-mark" x={x} y={y + (tree ? -21 : 32)}>{cut(names.join(', '), 16)}</text>}</g>
      })}
    </svg>
  )
}

/** Places on a circle with their links. */
export function Network({ links, oneWay }: { links: unknown[][]; oneWay: boolean }) {
  const names = [...new Set(links.flatMap(l => [l[0], l[1]]))].sort((a, b) => (typeof a === 'number' && typeof b === 'number' ? a - b : String(a).localeCompare(String(b))))
  if (!names.length || names.length > 14) return null
  const R = 40 + names.length * 7, at = (n: unknown) => { const a = (names.indexOf(n) / names.length) * Math.PI * 2 - Math.PI / 2; return [Math.cos(a) * R + R + 24, Math.sin(a) * R + R + 24] }
  return (
    <svg className="d-nodes" viewBox={`0 0 ${2 * R + 48} ${2 * R + 48}`} style={{ maxWidth: 2 * R + 48 }} role="img" aria-label="The places and their links">
      <defs><marker id="way" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 8 4 0 8z" fill="currentColor" /></marker></defs>
      {links.map((l, i) => {
        const [x, y] = at(l[0]), [u, v] = at(l[1]), d = Math.hypot(u - x, v - y) || 1
        return <g key={i}><path className="d-link" d={`M${x + ((u - x) / d) * 15} ${y + ((v - y) / d) * 15}L${u - ((u - x) / d) * 16} ${v - ((v - y) / d) * 16}`} markerEnd={oneWay ? 'url(#way)' : undefined} />{l.length > 2 && <text className="d-mark" x={x + (u - x) * 0.42} y={y + (v - y) * 0.42 - 3}>{String(l[2])}</text>}</g>
      })}
      {names.map(n => { const [x, y] = at(n); return <g key={String(n)} className="d-node"><circle cx={x} cy={y} r="15" /><text x={x} y={y + 4.5}>{cut(String(n), 5)}</text></g> })}
    </svg>
  )
}

/** Builds the drawing of a tree or linked list from the plain list in an example. */
export function plainShape(values: unknown[], kind: string): Shape {
  const text = (v: unknown) => String(v)
  if (kind === 'list') return { marks: {}, boxes: values.map((v, i) => [i, text(v), i + 1 < values.length ? i + 1 : null]) }
  const boxes: Shape['boxes'] = values.flatMap((v, i) => v === null ? [] : [[i, text(v), null, null] as Shape['boxes'][number]]), by = new Map(boxes.map(b => [b[0], b]))
  let next = 1
  for (let i = 0; i < values.length; i++) { const b = by.get(i); if (!b) continue; for (const side of [2, 3] as const) { if (by.has(next)) b[side] = next; next++ } }
  return { marks: {}, boxes }
}

function Part({ name, value, step, before, names }: { name: string; value: Value; step: Step; before?: Value; names: string[] }) {
  if (value.grid) return <Grid grid={value.grid} before={before?.grid} rows={step.pointers.filter(p => p.list === name).map(p => p.index)} />
  if (value.pairs) return <div className="d-bag">{value.pairs.map(([k, v]) => <span key={k} className={before?.pairs && before.pairs.find(p => p[0] === k)?.[1] !== v ? 'fresh' : ''}><b>{cut(k, 12)}</b> → {cut(v, 16)}</span>)}{!value.pairs.length && <p className="d-empty">empty</p>}</div>
  if (value.bag) return <div className="d-bag">{value.ordered && value.bag.length > 0 && <small>front</small>}{value.bag.map((v, i) => <span key={i} className={before?.bag && !before.bag.includes(v) ? 'fresh' : ''}><b>{cut(v, 14)}</b></span>)}{!value.bag.length && <p className="d-empty">empty</p>}</div>
  return <Row name={name} value={value.v as string[]} size={value.size} step={step} before={before && Array.isArray(before.v) ? before.v : undefined} names={names} />
}

/** One step of running code as a flat picture. What changed since the last step lights up. */
export function Drawing({ step, before, shapes }: { step: Step; before?: Step; shapes?: Shape[] }) {
  const parts = Object.entries(step.vars).filter(([, v]) => v.grid || v.pairs || v.bag || v.t === 'list' || v.t === 'stack')
  // A pointer into a grid marks a row there, and its value is listed below.
  const names = step.pointers.filter(p => !step.vars[p.list]?.grid).map(p => p.name), shape = step.shape === null || step.shape === undefined ? null : shapes?.[step.shape]
  // Nodes are drawn as nodes, not once more as a row.
  const rows = shape ? parts.filter(([, v]) => v.grid || v.pairs || v.bag || !String(v.v).includes('Node')) : parts
  const single = Object.entries(step.vars).filter(([name, v]) => (v.t === 'scalar' || (v.t === 'other' && !v.pairs && !v.bag && !(shape && String(v.v).startsWith('[')))) && !names.includes(name))
  const hidden = new Set(shape ? Object.values(shape.marks).flat() : [])
  return (
    <div className="drawing">
      {step.calls && step.calls.length > 1 && <p className="d-calls"><small>Open calls</small> {step.calls.slice(-6).map((c, i, all) => <span key={i} className={i === all.length - 1 ? 'now' : ''}>{cut(c, 40)}</span>)}</p>}
      {shape && <Nodes shape={shape} />}
      {rows.filter(([name]) => !hidden.has(name)).slice(0, 7).map(([name, v]) => <div className="d-part" key={name}><small>{name}</small><Part name={name} value={v} step={step} before={before?.vars[name]} names={names} /></div>)}
      {single.length > 0 && <div className="d-bag d-single">{single.filter(([name]) => !hidden.has(name)).map(([name, v]) => <span key={name} className={before && String(before.vars[name]?.v) !== String(v.v) ? 'fresh' : ''}><small>{name}</small> <b>{cut(String(v.v), 28)}</b></span>)}</div>}
    </div>
  )
}
