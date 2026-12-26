import { useEffect, useRef, useState } from 'react'
import { api, type Track } from '../api'
import type { Go, Place, Say } from '../App'
import { useTrack } from '../camps'
import { Switch, TRACKS } from '../ProblemList'
import { Prose } from '../Prose'

interface Card { id: string; kind: string; front: string; answer?: string; back: string; new: boolean; place: Place }
const GRADES = [['again', 'I did not know it'], ['hard', 'Almost'], ['good', 'I knew it']] as const

type Deck = Track | 'theory'
const DECKS = [...TRACKS, ['theory', 'Theory']] as const

export function Cards({ theory, go, say }: { theory?: boolean; go: Go; say: Say }) {
  const [chosen, setChosen] = useTrack(), [subject, setSubject] = useState(!!theory), track: Deck = subject ? 'theory' : chosen,
    setTrack = (d: Deck) => { setSubject(d === 'theory'); if (d !== 'theory') setChosen(d) }
  const [cards, setCards] = useState<Card[] | null>(null), [open, setOpen] = useState(false), [count, setCount] = useState(0), [learned, setLearned] = useState(0), busy = useRef(false), box = useRef<HTMLElement>(null)
  useEffect(() => {
    let current = true
    setCards(null); setOpen(false); setCount(0)
    api<{ cards: Card[]; learned: number }>(`/cards?track=${track}`).then(r => { if (current) { setCards(r.cards); setLearned(r.learned); say('think', r.cards.length ? 'Say the answer aloud first. Then turn the card.' : 'No cards left today. See you tomorrow.') } }).catch(e => say(null, e.message))
    return () => { current = false }
  }, [track])
  const card = cards?.[0]
  const grade = async (g: (typeof GRADES)[number][0]) => {
    if (!card || !open || busy.current) return
    busy.current = true
    try {
      await api(`/cards/${card.id}`, 'POST', { grade: g })
      const rest = cards!.slice(1)
      // A card you did not know comes once more before the end.
      setCards(g === 'again' ? [...rest, { ...card, new: false }] : rest)
      setOpen(false); if (g !== 'again') setCount(n => n + 1)
      if (g !== 'again' && !rest.length) say('combo', 'All cards done. That is how things stay in your head.')
      box.current?.focus()
    } catch (e) { say(null, (e as Error).message) } finally { busy.current = false }
  }
  const act = useRef({ grade, turn: () => {} })
  act.current = { grade, turn: () => { if (card) setOpen(true) } }
  useEffect(() => {
    const f = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.altKey || e.metaKey || (e.target as HTMLElement).closest('input, select, textarea, dialog')) return
      if (e.key === ' ' && !(e.target as HTMLElement).closest('button')) { e.preventDefault(); act.current.turn() }
      const g = GRADES[Number(e.key) - 1]
      if (g) act.current.grade(g[0])
    }
    addEventListener('keydown', f)
    return () => removeEventListener('keydown', f)
  }, [])
  return (
    <>
      <div className="row"><Switch<Deck> label="Cards about" value={track} options={DECKS} onChange={setTrack} />{cards && <span className="soft">{cards.length ? `${cards.length} to go` : `${count} done`}{learned > 0 && `, ${learned} well known`}</span>}</div>
      {cards && !card && <section className="sheet"><h2>{count ? 'Finished' : 'Nothing to do'}</h2><p>Cards come back after 1, 3, 7 and more days, always just before you would forget them. Up to 8 new ones appear each day.</p><div className="row"><button className="main" onClick={() => go({ screen: 'today' })}>Back to today’s plan</button><button onClick={() => go({ screen: 'train' })}>Training games</button></div></section>}
      {card && (
        <section className="sheet flash" ref={box} tabIndex={-1} aria-label="Flashcard">
          <div className="row"><h2>{card.kind}</h2>{card.new && <span className="soft">New</span>}</div>
          <div className="front"><Prose text={card.front} /></div>
          <div role="status">{open && <div className="back">{card.answer && <h3>{card.answer}</h3>}<Prose text={card.back} /></div>}</div>
          {open ? <div className="row">{GRADES.map(([g, name], i) => <button key={g} className={g === 'good' ? 'main' : ''} onClick={() => grade(g)}>{name} <small>{i + 1}</small></button>)}<button className="plain" onClick={() => go(card.place)}>Read more</button></div>
            : <div><button className="main" onClick={() => setOpen(true)}>Turn the card <small>Space</small></button></div>}
        </section>
      )}
    </>
  )
}
