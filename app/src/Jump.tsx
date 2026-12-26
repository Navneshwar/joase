import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'
import { api, type Theory, type HelpPage, type ProblemRow, type Shelf } from './api'
import type { Go, Place } from './App'

interface Entry { name: string; kind: string; words: string; place: Place }

/** Ctrl + K: type a few letters and go anywhere. */
export function Jump({ tabs, go, close }: { tabs: readonly (readonly [string, string])[]; go: Go; close: () => void }) {
  const [entries, setEntries] = useState<Entry[]>(() => [
    ...tabs.map(([id, name]) => ({ name, kind: 'Page', words: '', place: { screen: id } as Place })),
    ...([['bug', 'Break the code'], ['build', 'Rebuild the solution'], ['computer', 'Be the computer'], ['cost', 'Guess the cost'], ['cards', 'Flashcards']] as const).map(([game, name]) => ({ name, kind: 'Game', words: 'training', place: { screen: 'train', game } as Place })),
    { name: 'Quick notes', kind: 'Page', words: 'class professor', place: { screen: 'own', note: true } }])
  const [text, setText] = useState(''), [at, setAt] = useState(0), box = useRef<HTMLDialogElement>(null), list = useRef<HTMLUListElement>(null)
  useEffect(() => {
    box.current?.showModal()
    let here = true
    const add = (more: Entry[]) => { if (here) setEntries(old => [...old, ...more]) }
    api<ProblemRow[]>('/problems').then(x => add(x.map(p => ({ name: p.title, kind: p.asked ?? 'CSES', words: `${p.scene ?? ''} ${p.asked ?? ''}`, place: { screen: 'solve', problem: p.id, review: p.status === 'due' } })))).catch(() => {})
    api<Shelf[]>('/library').then(x => add(x.flatMap(s => s.methods.map(m => ({ name: m.title, kind: 'Method', words: s.title, place: { screen: 'learn', method: m.id } as Place }))))).catch(() => {})
    api<HelpPage[]>('/help').then(x => add(x.map(h => ({ name: h.title, kind: 'Help', words: h.words.join(' '), place: { screen: 'help', page: h.id } })))).catch(() => {})
    api<Theory[]>('/theory').then(x => add(x.map(t => ({ name: t.q, kind: t.subject, words: '', place: { screen: 'learn', theory: t.id } })))).catch(() => {})
    return () => { here = false }
  }, [])
  const found = useMemo(() => {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean)
    if (!words.length) return entries.slice(0, 12)
    const score = (e: Entry) => { const name = e.name.toLowerCase(), rest = e.words.toLowerCase(); let n = 0; for (const w of words) { const s = name.startsWith(w) ? 6 : name.includes(` ${w}`) ? 4 : name.includes(w) ? 2 : rest.includes(w) ? 1 : 0; if (!s) return 0; n += s } return n + (name === words.join(' ') ? 20 : 0) + (e.kind === 'Page' || e.kind === 'Game' ? 5 : 0) }
    return entries.map(e => ({ e, n: score(e) })).filter(x => x.n).sort((a, b) => b.n - a.n || a.e.name.length - b.e.name.length).slice(0, 12).map(x => x.e)
  }, [entries, text])
  useEffect(() => { list.current?.children[at]?.scrollIntoView({ block: 'nearest' }) }, [at])
  const open = (e?: Entry) => { if (e) { close(); go(e.place) } }
  const keys = (e: KeyboardEvent) => { if (e.key === 'ArrowDown') { e.preventDefault(); setAt(Math.min(found.length - 1, at + 1)) } else if (e.key === 'ArrowUp') { e.preventDefault(); setAt(Math.max(0, at - 1)) } else if (e.key === 'Enter') { e.preventDefault(); open(found[at]) } }
  return (
    <dialog ref={box} className="jump" aria-label="Go to" onClose={close} onClick={e => { if (e.target === box.current) close() }}>
      <input className="search" role="combobox" aria-expanded="true" aria-controls="jump-list" aria-activedescendant={found[at] ? `jump-${at}` : undefined} autoFocus placeholder="Go to a question, method, game or help page" aria-label="Go to" value={text} onChange={e => { setText(e.target.value); setAt(0) }} onKeyDown={keys} />
      <ul id="jump-list" role="listbox" ref={list}>{found.map((e, i) => <li key={`${e.kind}${e.name}${i}`} id={`jump-${i}`} role="option" aria-selected={i === at} onMouseMove={() => setAt(i)} onClick={() => open(e)}><span>{e.name}</span><small>{e.kind}</small></li>)}</ul>
      {!found.length && <p>Nothing has these letters.</p>}
    </dialog>
  )
}
