import { useCallback, useEffect, useRef, useState, type CSSProperties } from 'react'
import { isTauri } from '@tauri-apps/api/core'
import { api, type Move, type Settings, type State } from './api'
import { Knight, type Act } from './knight/Knight'
import { Jump } from './Jump'
import { Bar } from './phone/Bar'
import { PHONE } from './phone/host'
import { Welcome } from './phone/Model'
import { shell } from './phone/shell'
import { useKeyboard, useSmall } from './phone/small'
import { Hang } from './screens/Hang'
import { Help } from './screens/Help'
import { Interview } from './screens/Interview'
import { Journal } from './screens/Journal'
import { Learn } from './screens/Learn'
import { Own } from './screens/Own'
import { Practice } from './screens/Practice'
import { Questions } from './screens/Questions'
import { Report } from './screens/Report'
import { Roadmap } from './screens/Roadmap'
import { Scratch } from './screens/Scratch'
import { SettingsPage } from './screens/SettingsPage'
import { Solve } from './screens/Solve'
import { Today } from './screens/Today'
import { Train } from './screens/Train'

export type Game = 'bug' | 'build' | 'computer' | 'cost' | 'cards' | 'hydra'
export type Place = { screen: 'scratch' } | { screen: 'today' } | { screen: 'train'; game?: Game; id?: string } | { screen: 'hang' } | { screen: 'roadmap' } | { screen: 'practice'; topic?: string } | { screen: 'solve'; problem: string; review: boolean; from?: 'today'; interview?: { id: number; ends: string } } | { screen: 'learn'; method?: string; quiz?: boolean; tool?: string; theory?: string } | { screen: 'report' } | { screen: 'questions' } | { screen: 'interview'; tests?: boolean } | { screen: 'help'; page?: string } | { screen: 'own'; note?: boolean } | { screen: 'journal' } | { screen: 'settings' }
export type Go = (place: Place) => void
export type Say = (move: Move | null, text: string) => void

const TABS = [['roadmap', 'Roadmap'], ['today', 'Today'], ['practice', 'Practice'], ['learn', 'Learn'], ['train', 'Train'], ['questions', 'Questions'], ['interview', 'Interview'], ['own', 'My problems'], ['journal', 'Journal'], ['hang', 'Hang out'], ['help', 'Help'], ['settings', 'Settings']] as const
const LINES = { scratch: 'Paste anything. Nothing counts here.', today: 'One step after the other.', report: 'The honest version. You can take it.', train: 'Pick a game. Five minutes are enough.', hang: 'No code now. Talk to me.', roadmap: 'Choose a camp to see how far you are.', practice: 'Choose a toy to open its topic.', learn: 'Pick a method and watch it move.', questions: 'Search for a question by its name.', interview: 'A clock, no hints. Like the real thing.', help: 'Ask me, or look it up yourself.', own: 'Type your notes as fast as you like. I will tidy them up.', journal: 'Choose a stack to open the code inside.', settings: 'Choose who stands here.' }
const prefersStill = matchMedia('(prefers-reduced-motion: reduce)')

export default function App() {
  const [state, setState] = useState<State | null>(null), [error, setError] = useState(''), [place, setPlace] = useState<Place>({ screen: 'roadmap' }), [jump, setJump] = useState(false)
  const [act, setAct] = useState<Act>({ move: null, text: 'Welcome. Your next camp has the red flag.', id: 0 })
  const [systemStill, setSystemStill] = useState(prefersStill.matches)
  const wanted = useRef<Settings | null>(null), saving = useRef(Promise.resolve())
  const small = useSmall(), keyboard = useKeyboard(), trail = useRef<Place[]>([])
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
  const here = useRef(place)
  here.current = place
  const go = useCallback<Go>(p => {
    // The phone's back button walks this way back.
    if (here.current.screen !== 'solve' || !here.current.interview) trail.current = [...trail.current.slice(-30), here.current]
    if (!isTauri()) history.pushState(null, '')
    setPlace(p); setJump(false)
    refresh()
    // On a phone his words lie over the page, so there he only speaks when he has something to say.
    if (p.screen !== 'solve') say(null, small ? '' : LINES[p.screen])
  }, [refresh, say, small])
  useEffect(refresh, [refresh])
  useEffect(() => {
    const back = () => { const p = trail.current.pop(); if (p) { setPlace(p); setJump(false); refresh() } }
    addEventListener('popstate', back)
    // Asked by the Android app first: an open window closes before the page changes.
    Object.assign(window, { joaseBack: () => { const d = document.querySelector<HTMLDialogElement>('dialog[open]'); d?.close(); return !!d } })
    return () => removeEventListener('popstate', back)
  }, [refresh])
  // The bar of the phone itself takes the colour of the page.
  useEffect(() => { const el = document.querySelector('.app, .start'); if (el) { const c = getComputedStyle(el), back = c.getPropertyValue('--back').trim(); document.querySelector('meta[name=theme-color]')?.setAttribute('content', back); shell?.color(back, c.getPropertyValue('--bar').trim()) } }, [place.screen, !state])
  // The professor starts talking: one shortcut from anywhere. Not during an interview, nor on that page itself, where a half-filled form could be lost.
  const testing = place.screen === 'solve' && !!place.interview
  const busy = place.screen === 'own' || testing
  useEffect(() => {
    const f = (e: KeyboardEvent) => { if (e.altKey && !e.ctrlKey && e.key.toLowerCase() === 'n' && !busy) { e.preventDefault(); go({ screen: 'own', note: true }) }
      if (e.ctrlKey && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k' && !testing) { e.preventDefault(); setJump(true) } }
    addEventListener('keydown', f)
    return () => removeEventListener('keydown', f)
  }, [go, busy, testing])
  useEffect(() => { const f = () => setSystemStill(prefersStill.matches); prefersStill.addEventListener('change', f); return () => prefersStill.removeEventListener('change', f) }, [])

  if (!state) return <main className="start"><img src={`${import.meta.env.BASE_URL}favicon.svg`} alt="" width="96" /><h1>JOASE</h1><p role="status">{error || (PHONE ? 'Waking the knight. This takes a few seconds.' : 'Waking the knight.')}</p>{error && <button className="main" onClick={refresh}>Try again</button>}</main>
  const still = systemStill || state.settings.reduced_motion
  return (
    <div className={`app ${place.screen}${small ? ' small' : ''}${small && keyboard ? ' keyboard' : ''}`} style={{ '--code-size': `${state.settings.code_size}px` } as CSSProperties}>
      {!small && <header>
        <span className="logo"><img src={`${import.meta.env.BASE_URL}favicon.svg`} alt="" width="40" />JOASE</span>
        <nav aria-label="Main">{TABS.map(([id, name]) => <button key={id} aria-current={place.screen === id ? 'page' : undefined} onClick={() => go({ screen: id })}>{name}</button>)}</nav>
        {!testing && <button className="seek" title="Ctrl + K" aria-label="Go to anything" onClick={() => setJump(true)}>⌕</button>}
      </header>}
      <main>
        {place.screen === 'roadmap' && <Roadmap state={state} go={go} still={still} />}
        {place.screen === 'today' && <Today state={state} go={go} say={say} change={change} />}
        {place.screen === 'practice' && <Practice state={state} topic={place.topic} go={go} say={say} still={still} />}
        {place.screen === 'solve' && <Solve key={`${place.problem}${place.interview?.id ?? ''}`} id={place.problem} review={place.review} from={place.from} interview={place.interview} state={state} go={go} say={say} still={still} refresh={refresh} />}
        {place.screen === 'learn' && <Learn key={place.theory} state={state} tool={place.tool} theory={place.theory} method={place.method} quiz={place.quiz} go={go} say={say} still={still} />}
        {place.screen === 'scratch' && <Scratch state={state} go={go} say={say} still={still} />}
        {place.screen === 'train' && <Train key={`${place.game}${place.id}`} game={place.game} id={place.id} go={go} say={say} />}
        {place.screen === 'hang' && <Hang state={state} say={say} change={change} />}
        {place.screen === 'questions' && <Questions state={state} go={go} say={say} />}
        {place.screen === 'interview' && <Interview tests={place.tests} go={go} say={say} />}
        {place.screen === 'report' && <Report go={go} say={say} />}
        {place.screen === 'help' && <Help state={state} page={place.page} go={go} say={say} />}
        {place.screen === 'own' && <Own note={place.note} state={state} go={go} say={say} />}
        {place.screen === 'journal' && <Journal state={state} go={go} say={say} still={still} />}
        {place.screen === 'settings' && <SettingsPage state={state} say={say} change={change} refresh={refresh} />}
      </main>
      {jump && <Jump tabs={[...TABS, ['report', 'My report'], ['scratch', 'Scratchpad']]} go={go} close={() => setJump(false)} />}
      {small && place.screen !== 'solve' && <Bar place={place} go={go} search={() => setJump(true)} />}
      <Welcome />
      <Knight small={small} act={act} settings={state.settings} still={still} />
    </div>
  )
}
