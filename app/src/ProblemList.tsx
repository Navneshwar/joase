import type { ProblemRow } from './api'

export const LEVEL: Record<string, string> = { easy: 'Easy', medium: 'Medium', hard: 'Hard', own: 'Added by you' }
export const WORD = { new: 'New', tried: 'Tried', solved: 'Solved', due: 'Due for review' }

export const ProblemList = ({ rows, open }: { rows: ProblemRow[]; open: (p: ProblemRow) => void }) => (
  <ul className="problems">{rows.map(p => (
    <li key={p.id}><button onClick={() => open(p)}>
      <span>{p.title}{p.asked && <small className="asked">{p.asked}</small>}</span><small>{LEVEL[p.difficulty]}</small><small className={`status ${p.status}`}>{WORD[p.status]}</small>
    </button></li>
  ))}</ul>
)

export const Switch = <T extends string>({ label, value, options, onChange }: { label: string; value: T; options: readonly (readonly [T, string])[]; onChange: (v: T) => void }) => (
  <div className="switch" role="group" aria-label={label}>{options.map(([id, name]) => <button key={id} type="button" aria-pressed={id === value} onClick={() => onChange(id)}>{name}</button>)}</div>
)
export const TRACKS = [['python', 'Python'], ['sql', 'SQL']] as const
