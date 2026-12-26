import { useEffect, useMemo, useState } from 'react'
import { api, type ProblemRow, type Shelf, type State, type StudyList } from '../api'
import type { Go, Say } from '../App'
import { useTrack } from '../camps'
import { ProblemList, Switch, TRACKS } from '../ProblemList'

const PAGE = 60
// Kept while the app is open, so that the list looks the same after solving a problem.
let last = { track: '', search: '', level: '', status: '', topic: '', method: '', list: '', extra: false }

export function Questions({ state, go, say }: { state: State; go: Go; say: Say }) {
  const [lists, setLists] = useState<StudyList[]>([])
  const [track, setTrack] = useTrack(), [rows, setRows] = useState<ProblemRow[] | null>(null), [shelves, setShelves] = useState<Shelf[]>([]), [want, setWant] = useState(() => last.track === track ? last : { ...last, topic: '', method: '', list: '' }), [most, setMost] = useState(PAGE)
  useEffect(() => { api<ProblemRow[]>('/problems').then(setRows).catch(e => say(null, e.message)); api<Shelf[]>('/library').then(setShelves).catch(() => {}); api<StudyList[]>('/lists').then(setLists).catch(() => {}) }, [])
  const set = (part: Partial<typeof last>) => { last = { ...want, track, ...part }; setWant(last); setMost(PAGE) }
  const topics = state.topics.filter(t => t.track === track), methods = shelves.filter(s => s.track === track && (!want.topic || s.id === want.topic)).flatMap(s => s.methods)
  const found = useMemo(() => {
    const words = want.search.toLowerCase().split(/\s+/).filter(Boolean)
    return (rows ?? []).filter(p => p.lang === track && (p.asked || want.extra) && (!want.level || p.difficulty === want.level) && (!want.status || p.status === want.status) && (!want.topic || p.topic === want.topic) && (!want.method || p.method === want.method) && (!want.list || p.lists.includes(want.list))
      && words.every(w => `${p.title} ${p.scene ?? ''} ${p.asked ?? ''}`.toLowerCase().includes(w)))
  }, [rows, want, track])
  const open = (p: ProblemRow) => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })
  const list = lists.find(l => l.id === want.list), left = list ? (rows ?? []).filter(p => p.lists.includes(list.id) && !p.solved).length : 0, days = Math.ceil(left / state.settings.goal)
  const finish = new Date(Date.now() + Math.max(0, days - 1) * 86_400_000).toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' })
  const lucky = () => { const fresh = found.filter(p => p.status === 'new'), from = fresh.length ? fresh : found; if (from.length) open(from[Math.floor(Math.random() * from.length)]) }
  return (
    <div className="page">
      <h1>Interview questions</h1>
      <p>Known questions from LeetCode, DataLemur and CSES, told in our own words, each with its real name and a link.</p>
      <div className="row">
        <Switch label="Language" value={track} options={TRACKS} onChange={t => { setTrack(t); set({ track: t, topic: '', method: '', list: '' }) }} />
        <input className="search" type="search" placeholder="Name or number, for example Two Sum" aria-label="Search questions" value={want.search} onChange={e => set({ search: e.target.value })} />
        <button onClick={lucky} disabled={!found.length}>Pick one for me</button>
      </div>
      <div className="row filters">
        <label>List <select value={want.list} onChange={e => set({ list: e.target.value })}><option value="">All questions</option>{lists.filter(l => l.track === track).map(l => <option key={l.id} value={l.id}>{l.title}</option>)}</select></label>
        <label>Level <select value={want.level} onChange={e => set({ level: e.target.value })}><option value="">Any</option><option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option></select></label>
        <label>State <select value={want.status} onChange={e => set({ status: e.target.value })}><option value="">Any</option><option value="new">New</option><option value="tried">Tried</option><option value="solved">Solved</option><option value="due">Due for review</option></select></label>
        <label>Topic <select value={want.topic} onChange={e => set({ topic: e.target.value, method: '' })}><option value="">Any</option>{topics.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}</select></label>
        <label>Method <select value={want.method} onChange={e => set({ method: e.target.value })}><option value="">Any</option>{methods.map(m => <option key={m.id} value={m.id}>{m.title}</option>)}</select></label>
        {track === 'python' && <label><input type="checkbox" checked={want.extra} onChange={e => set({ extra: e.target.checked })} /> With extra practice from CSES</label>}
      </div>
      {rows && <p className="soft" role="status">{found.length === 1 ? '1 question' : `${found.length} questions`}, {found.filter(p => p.solved).length} solved</p>}
      {list && rows && <p>{left ? `${list.title}: ${left} to go. With ${state.settings.goal} a day you finish on ${finish}.` : `You have solved all of ${list.title}.`}</p>}
      <ProblemList rows={found.slice(0, most)} open={open} />
      {found.length > most && <div><button onClick={() => setMost(most + PAGE)}>Show more</button></div>}
    </div>
  )
}
