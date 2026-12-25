import { useCallback, useEffect, useRef, useState } from 'react'
import { api, type Move, type Settings, type State } from './api'
import { Knight, type Act } from './knight/Knight'
import { Journal } from './screens/Journal'
import { Own } from './screens/Own'
import { Practice } from './screens/Practice'
import { Roadmap } from './screens/Roadmap'
import { SettingsPage } from './screens/SettingsPage'
import { Solve } from './screens/Solve'

export type Place = { screen: 'roadmap' } | { screen: 'practice'; topic?: string } | { screen: 'solve'; problem: string; review: boolean } | { screen: 'own' } | { screen: 'journal' } | { screen: 'settings' }
export type Go = (place: Place) => void
export type Say = (move: Move | null, text: string) => void

const TABS = [['roadmap', 'Roadmap'], ['practice', 'Practice'], ['own', 'My problems'], ['journal', 'Journal'], ['settings', 'Settings']] as const
const LINES = { roadmap: 'Click a camp to see how far you are.', practice: 'Click a toy to open its topic.', own: 'Paste a problem and I will test your code for it.', journal: 'Click a stack to open the code inside.', settings: 'Choose who stands here.' }
const prefersStill = matchMedia('(prefers-reduced-motion: reduce)')

export default function App() {
  const [state, setState] = useState<State | null>(null), [error, setError] = useState(''), [place, setPlace] = useState<Place>({ screen: 'roadmap' })
  const [act, setAct] = useState<Act>({ move: null, text: 'Welcome. Your next camp has the red flag.', id: 0 })
  const [systemStill, setSystemStill] = useState(prefersStill.matches)
  const wanted = useRef<Settings | null>(null), saving = useRef(Promise.resolve())
  const latest = useRef(state)
  latest.current = state
  const asked = useRef(0)
  const refresh = useCallback(() => { const mine = ++asked.current; api<State>('/state').then(s => { if (mine !== asked.current) return; setState(wanted.current ? { ...s, settings: wanted.current } : s); setError('') }).catch(e => setError(e.message)) }, [])
  const say = useCallback<Say>((move, text) => setAct(a => ({ move, text, id: a.id + 1 })), [])
  // Show a change at once, then save changes one after another, so an older choice can never win.
  const change = useCallback((part: Partial<Settings>) => {
    const settings = { ...(wanted.current ?? latest.current!.settings), ...part }
    wanted.current = settings
    asked.current++ // an answer already on its way holds the old settings
    setState(s => s && { ...s, settings })
    saving.current = saving.current.then(async () => {
      try { await api('/settings', 'PUT', settings) } catch (e) { say(null, (e as Error).message) }
      if (wanted.current === settings) { wanted.current = null; refresh() }
    })
  }, [refresh, say])
  const go = useCallback<Go>(p => {
    setPlace(p)
    refresh()
    if (p.screen !== 'solve') say(null, LINES[p.screen])
  }, [refresh, say])
  useEffect(refresh, [refresh])
  useEffect(() => { const f = () => setSystemStill(prefersStill.matches); prefersStill.addEventListener('change', f); return () => prefersStill.removeEventListener('change', f) }, [])

  if (!state) return <main className="start"><img src="/favicon.svg" alt="" width="96" /><h1>JOASE</h1><p role="status">{error || 'Waking the knight.'}</p>{error && <button className="main" onClick={refresh}>Try again</button>}</main>
  const still = systemStill || state.settings.reduced_motion
  return (
    <div className={`app ${place.screen}`}>
      <header>
        <span className="logo"><img src="/favicon.svg" alt="" width="40" />JOASE</span>
        <nav aria-label="Main">{TABS.map(([id, name]) => <button key={id} aria-current={place.screen === id ? 'page' : undefined} onClick={() => go({ screen: id })}>{name}</button>)}</nav>
      </header>
      <main>
        {place.screen === 'roadmap' && <Roadmap state={state} go={go} still={still} />}
        {place.screen === 'practice' && <Practice state={state} topic={place.topic} go={go} say={say} still={still} />}
        {place.screen === 'solve' && <Solve key={place.problem} id={place.problem} review={place.review} state={state} go={go} say={say} still={still} refresh={refresh} />}
        {place.screen === 'own' && <Own go={go} say={say} />}
        {place.screen === 'journal' && <Journal state={state} say={say} still={still} />}
        {place.screen === 'settings' && <SettingsPage state={state} say={say} change={change} refresh={refresh} />}
      </main>
      <Knight act={act} settings={state.settings} still={still} />
    </div>
  )
}
