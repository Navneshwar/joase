import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, type Move, type Settings, type State } from '../api'
import type { Say } from '../App'
import { PHONE } from '../phone/host'
import { shell } from '../phone/shell'
import { Switch } from '../ProblemList'

interface Line { who: 'me' | 'knight'; text: string }
interface Burn { id: string; title: string; heat: number; line: string }
interface Report { score: number; word: string; burns: Burn[]; praise: string }

const LEVELS = [['kind', 'Kind'], ['cheeky', 'Cheeky'], ['savage', 'Savage']] as const
const HELLO = ['Finally, a break. So, what happened today?', 'You came to talk to me? Not the code? I am touched. What is up?', 'Sit down, I kept the good stone for you. How was your day?', 'I was about to nap in my armour. This is better. Tell me something.']
const NUDGE = ['Still there? I can hear you scrolling.', 'I will just stand here then. Dramatically.', 'Fine, I will start: is cereal a soup?', 'You went quiet. Did you go to the kitchen without me?']
const STARTERS = ['Roast me', 'Tell me a joke', 'I had a long day', 'Would you rather', 'What should I eat?']
const pick = (x: string[]) => x[Math.floor(Math.random() * x.length)]

// Kept while the app is open, so a look at another page does not end the talk. Never written to the disk.
let talk: Line[] = [], serious = false
export const forgetTalk = () => { talk = []; serious = false }

const hush = () => { if (shell) shell.hush(); else if ('speechSynthesis' in window) speechSynthesis.cancel() }

export function Hang({ state, say, change }: { state: State; say: Say; change: (part: Partial<Settings>) => void }) {
  const [lines, setLines] = useState<Line[]>(() => talk.length ? talk : [{ who: 'knight', text: pick(HELLO) }]), [text, setText] = useState(''), [busy, setBusy] = useState(false)
  const [report, setReport] = useState<Report | null>(null), [aloud, setAloud] = useState(() => localStorage.getItem('joase.voice') === 'on')
  const end = useRef<HTMLLIElement>(null), here = useRef(true), nudged = useRef(false), box = useRef<HTMLInputElement>(null)
  const level = state.settings.roast
  talk = lines

  useEffect(() => {
    here.current = true
    api('/hang/enter', 'POST').catch(() => {})
    return () => { here.current = false; hush(); api('/hang/leave', 'POST').catch(() => {}) }
  }, [])
  // The level is saved first, then the lines are read in the new tone.
  useEffect(() => { const t = setTimeout(() => api<Report>('/roast').then(r => { if (here.current) setReport(r) }).catch(() => {}), 250); return () => clearTimeout(t) }, [level])
  useEffect(() => { end.current?.scrollIntoView({ block: 'nearest' }) }, [lines, busy])
  const speak = (words: string) => {
    if (!aloud) return
    if (shell) return shell.speak(words.replace(/\p{Extended_Pictographic}/gu, ''))
    if (!('speechSynthesis' in window)) return
    speechSynthesis.cancel()
    const voices = speechSynthesis.getVoices(), voice = voices.find(v => v.lang === navigator.language) ?? voices.find(v => v.lang.startsWith('en')) ?? null
    speechSynthesis.speak(Object.assign(new SpeechSynthesisUtterance(words.replace(/\p{Extended_Pictographic}/gu, '')), { voice, pitch: 0.8, rate: 1.05 }))
  }
  const answer = (words: string, move: Move | null) => { setLines(old => [...old, { who: 'knight', text: words }]); say(move, words.length > 200 ? 'I wrote you something.' : words); speak(words) }
  // A friend speaks up once when it gets quiet, but not after something serious.
  useEffect(() => {
    if (busy || text || nudged.current || serious || lines.length < 3) return
    const t = setTimeout(() => { nudged.current = true; answer(pick(NUDGE), 'think') }, 60_000)
    return () => clearTimeout(t)
  }, [lines, busy, text])

  const send = async (words: string) => {
    const mine = words.trim()
    if (!mine || busy) return
    const next: Line[] = [...lines, { who: 'me', text: mine }]
    setLines(next); setText(''); setBusy(true); nudged.current = false
    try {
      const r = await api<{ text: string; move: Move; mood: string }>('/hang', 'POST', { lines: next.slice(-20) })
      serious = r.mood === 'soft' || r.mood === 'care'
      if (here.current) answer(r.text, r.move)
      else talk = [...next, { who: 'knight', text: r.text }]
    } catch (e) { say(null, (e as Error).message) } finally { setBusy(false); box.current?.focus() }
  }
  const voice = () => { const on = !aloud; setAloud(on); localStorage.setItem('joase.voice', on ? 'on' : 'off'); if (!on) hush() }
  return (
    <div className="page hang">
      <h1>Hang out</h1>
      <div className="row">
        <Switch label="How hard I roast you" value={level} options={LEVELS} onChange={v => { change({ roast: v }); say(v === 'savage' ? 'slash' : 'think', v === 'savage' ? 'Oh, it is on.' : v === 'kind' ? 'Soft gloves. Got it.' : 'A little teasing keeps you awake.') }} />
        <label className="tick"><input type="checkbox" checked={aloud} onChange={voice} /> Speak aloud</label>
        <button className="plain" disabled={busy} onClick={() => { setLines([{ who: 'knight', text: pick(HELLO) }]); serious = false }}>Start over</button>
      </div>
      <section className="sheet">
        <ul className="talk" aria-label="Our talk" aria-live="polite">{lines.map((l, i) => <li key={i} className={l.who === 'me' ? 'mine' : 'his'}>{l.text}</li>)}{busy && <li className="his soft">{state.ai.status === 'ready' ? 'Typing. The first answer can take a minute or two while I wake up.' : 'Typing'}</li>}<li ref={end} className="end" aria-hidden="true" /></ul>
        <form className="row" onSubmit={(e: FormEvent) => { e.preventDefault(); send(text) }}><input ref={box} className="search" autoFocus maxLength={2000} aria-label="Your message" placeholder="Say anything" value={text} onChange={e => setText(e.target.value)} /><button className="main" disabled={busy}>Send</button></form>
        <div className="row chips">{STARTERS.map(s => <button key={s} disabled={busy} onClick={() => send(s)}>{s}</button>)}</div>
        <p className="soft">Runs only on this device. The talk is forgotten when you close JOASE. I am a program, so don't trust me with facts.{PHONE ? ' The microphone on your keyboard types what you say.' : ' Press Windows + H to talk instead of typing. That part is made by Windows and needs the internet.'}</p>
      </section>
      {report && (
        <section className="sheet">
          <div className="row"><h2>Roast meter</h2><strong>{report.score} of 100: {report.word}</strong></div>
          <div className="meter" role="meter" aria-label="Roast meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={report.score}><i style={{ width: `${report.score}%` }} /></div>
          <ul className="burns">{report.burns.map(b => <li key={b.id}><div><strong>{b.title}</strong><p>{b.line}</p></div><span className="meter" aria-label={`Heat ${b.heat} of 100`} role="img"><i style={{ width: `${b.heat}%` }} /></span></li>)}</ul>
          <p>{report.praise}</p>
          <p className="soft">Every number comes from your own history. The meter is the average of your three hottest habits, so it falls when you work on them.</p>
        </section>
      )}
    </div>
  )
}
