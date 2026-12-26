import { useState } from 'react'

const PER_SECOND = 2e7, LIMIT = 5
const COSTS: [string, string, (n: number) => number][] = [
  ['O(log n)', 'halve it each time', n => Math.log2(n)], ['O(n)', 'one loop', n => n], ['O(n log n)', 'sort it', n => n * Math.log2(n)],
  ['O(n²)', 'a loop in a loop', n => n * n], ['O(n³)', 'three loops', n => n ** 3], ['O(2ⁿ)', 'every selection', n => 2 ** n],
]
const time = (s: number) => (s < 0.001 ? 'at once' : s < 1 ? `${Math.round(s * 1000)} ms` : s < 120 ? `${s.toFixed(1)} s` : s < 7200 ? `${Math.round(s / 60)} minutes` : s < 172800 ? `${Math.round(s / 3600)} hours` : s < 3e9 ? `${Math.round(s / 86400).toLocaleString()} days` : 'longer than your life')

/** How long each kind of code takes in Python for an input of this size. Bars grow by powers of ten. */
export function Speed() {
  const [power, setPower] = useState(3), n = Math.round(10 ** power)
  return (
    <div className="speed">
      <label>Size of the input: <strong>{n.toLocaleString()}</strong><input type="range" min={1} max={6} step={0.1} value={power} onChange={e => setPower(Number(e.target.value))} /></label>
      <ul>{COSTS.map(([name, how, steps]) => {
        const s = steps(n) / PER_SECOND, slow = s > LIMIT
        return <li key={name} className={slow ? 'slow' : ''}><b>{name}</b><small>{how}</small><span className="track"><i style={{ width: `${Math.min(100, Math.max(1.5, ((Math.log10(Math.max(s, 1e-7)) + 7) / 10) * 100))}%` }} /></span><span>{time(s)}{slow && ', too slow'}</span></li>
      })}</ul>
      <p className="soft">Rough numbers for Python. JOASE stops your code after {LIMIT} seconds.</p>
    </div>
  )
}
