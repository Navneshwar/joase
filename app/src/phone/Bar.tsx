import { useEffect, useRef, useState } from 'react'
import type { Place } from '../App'

const ICONS: Record<string, string> = {
  roadmap: 'M3 19 9.5 7l4 7 2.5-4 5 9ZM9.5 7V3l4 1.6-4 1.6',
  today: 'M5 5h14v15H5ZM5 9.5h14M9 3v4M15 3v4M9 14.5l2.2 2.2L15.5 12',
  learn: 'M12 6.5C10 5 7 4.5 4 4.8v13.4c3-.3 6 .2 8 1.8 2-1.6 5-2.1 8-1.8V4.8c-3-.3-6 .2-8 1.7ZM12 6.5V20',
  questions: 'M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM15.3 15.3 20.5 20.5',
}
const LEFT = [['roadmap', 'Roadmap'], ['today', 'Today']] as const, RIGHT = [['learn', 'Learn'], ['questions', 'Questions']] as const
const MENU = [['practice', 'Practice', 'Every topic, one by one'], ['interview', 'Interview', 'Tests with a clock'], ['train', 'Train', 'Short games and cards'], ['own', 'My problems', 'Notes from class'], ['scratch', 'Scratchpad', 'Run any code'], ['report', 'My report', 'Your level, your next step'], ['journal', 'Journal', 'Your mistakes'], ['hang', 'Hang out', 'Talk to the knight'], ['help', 'Help', 'Errors and ideas explained'], ['settings', 'Settings', 'AI, display, your data']] as const

/** The bar at the thumb. The knight stands in the middle of it and is the menu. */
export function Bar({ place, go, search }: { place: Place; go: (p: Place) => void; search: () => void }) {
  const [open, setOpen] = useState(false), sheet = useRef<HTMLDialogElement>(null)
  useEffect(() => { if (open) sheet.current?.showModal(); else sheet.current?.close() }, [open])
  const visit = (screen: string) => { setOpen(false); go({ screen } as Place) }
  const tab = ([id, name]: readonly [string, string]) => <button key={id} aria-current={place.screen === id ? 'page' : undefined} onClick={() => visit(id)}><svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICONS[id]} /></svg>{name}</button>
  return (
    <>
      <nav className="bar" aria-label="Main">
        {LEFT.map(tab)}
        <button className="post" aria-haspopup="dialog" aria-expanded={open} onClick={() => setOpen(true)}>Menu</button>
        {RIGHT.map(tab)}
      </nav>
      <dialog ref={sheet} className="menu" aria-label="Menu" onClose={() => setOpen(false)} onClick={e => { if (e.target === sheet.current) setOpen(false) }}>
        {open && <>
          <button className="find" onClick={() => { setOpen(false); search() }}>Find a question, method or page</button>
          <ul>{MENU.map(([id, name, about]) => <li key={id}><button aria-current={place.screen === id ? 'page' : undefined} onClick={() => visit(id)}><strong>{name}</strong><span>{about}</span></button></li>)}</ul>
        </>}
      </dialog>
    </>
  )
}
