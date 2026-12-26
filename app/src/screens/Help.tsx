import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { api, type HelpPage, type State } from '../api'
import type { Go, Say } from '../App'
import { Prose } from '../Prose'
import { Speed } from '../Speed'

interface Source { id: string; title: string; method: boolean; theory: boolean }
interface Answer { question: string; text: string; sources: Source[]; ai: boolean }

/** Finds pages by words, best first. Used here and beside the editor. */
export function search(pages: HelpPage[], text: string) {
  const words = text.toLowerCase().split(/[^\w]+/).filter(w => w.length > 1).map(w => w.length > 4 ? w.replace(/(ies|y|ing|es|s)$/, '') : w)
  if (!words.length) return pages
  return pages.map(p => ({ p, score: words.reduce((n, w) => n + (p.title.toLowerCase().includes(w) ? 5 : 0) + (p.words.some(x => x.startsWith(w)) ? 3 : 0) + (p.body.toLowerCase().includes(w) ? 1 : 0), 0) }))
    .filter(x => x.score > 0).sort((a, b) => b.score - a.score).map(x => x.p)
}

export function Help({ state, page, go, say }: { state: State; page?: string; go: Go; say: Say }) {
  const [pages, setPages] = useState<HelpPage[]>([]), [words, setWords] = useState(''), [open, setOpen] = useState(page ?? '')
  const [question, setQuestion] = useState(''), [answers, setAnswers] = useState<Answer[]>([]), [busy, setBusy] = useState(false), top = useRef<HTMLElement>(null)
  useEffect(() => { api<HelpPage[]>('/help').then(setPages).catch(e => say(null, e.message)) }, [])
  useEffect(() => { if (page) setOpen(page) }, [page])
  const found = useMemo(() => search(pages, words), [pages, words]), groups = [...new Set(found.map(p => p.group))], shown = pages.find(p => p.id === open)
  const show = (id: string) => { setOpen(id); top.current?.scrollIntoView({ block: 'nearest' }) }
  const ask = async (e: FormEvent) => {
    e.preventDefault()
    const text = question.trim()
    if (text.length < 2 || busy) return
    setBusy(true); say('think', 'Let me look it up.')
    try { const a = await api<Omit<Answer, 'question'>>('/help/ask', 'POST', { text }); setAnswers(old => [{ ...a, question: text }, ...old]); setQuestion(''); say('point', a.ai ? 'Here is my answer. Check it against the pages below it.' : a.text) } catch (x) { say(null, (x as Error).message) } finally { setBusy(false) }
  }
  return (
    <div className="page">
      <h1>Help desk</h1>
      <form className="sheet" onSubmit={ask}>
        <label htmlFor="question"><strong>Ask anything about Python, SQL or a method</strong></label>
        <div className="row"><input id="question" className="search" maxLength={1000} placeholder="Why does my loop skip values when I remove them?" value={question} onChange={e => setQuestion(e.target.value)} /><button className="main" disabled={busy}>{busy ? 'Thinking' : 'Ask'}</button></div>
        <p className="soft">{state.ai.status === 'ready' ? 'The AI answers on this device. It can be wrong.' : 'The AI is not running, so you get the best pages instead.'}</p>
        {answers.map((a, i) => (
          <article key={answers.length - i} className="answer"><p><strong>{a.question}</strong></p><Prose text={a.text} />
            {a.sources.length > 0 && <p className="row"><span className="soft">Read more:</span>{a.sources.map(s => <button type="button" className="plain" key={s.id} onClick={() => s.theory ? go({ screen: 'learn', theory: s.id }) : s.method ? go({ screen: 'learn', method: s.id }) : show(s.id)}>{s.title}</button>)}</p>}
          </article>
        ))}
      </form>
      <section ref={top}>{shown && <article className="sheet"><div className="row"><h2>{shown.title}</h2><button className="plain" onClick={() => setOpen('')}>Close</button></div>{shown.id === 'how-fast' && <Speed />}<Prose text={shown.body} /></article>}</section>
      <input className="search" type="search" placeholder="Search the pages" aria-label="Search the pages" value={words} onChange={e => setWords(e.target.value)} />
      {groups.map(g => <section key={g}><h2>{g}</h2><ul className="links">{found.filter(p => p.group === g).map(p => <li key={p.id}><button className="plain" aria-expanded={p.id === open} onClick={() => show(p.id)}>{p.title}</button></li>)}</ul></section>)}
      {pages.length > 0 && !found.length && <p>No page has these words. Ask the question above instead.</p>}
    </div>
  )
}

/** A small search beside the editor, so that nobody has to leave the problem. */
export function Lookup({ start, close }: { start: string; close: () => void }) {
  const [pages, setPages] = useState<HelpPage[]>([]), [words, setWords] = useState(''), [open, setOpen] = useState(start)
  useEffect(() => { api<HelpPage[]>('/help').then(setPages).catch(() => {}) }, [])
  useEffect(() => { setOpen(start) }, [start])
  const found = search(pages.filter(p => p.group !== 'Using JOASE'), words), shown = pages.find(p => p.id === open)
  return (
    <section className="lookup" aria-label="Look something up">
      <div className="row"><input className="search" type="search" autoFocus={!start} placeholder="sort, dictionary, left join" aria-label="Look something up" value={words} onChange={e => { setWords(e.target.value); setOpen('') }} /><button onClick={close}>Close</button></div>
      {shown ? <article><button className="plain" onClick={() => setOpen('')}>All pages</button><h2>{shown.title}</h2>{shown.id === 'how-fast' && <Speed />}<Prose text={shown.body} /></article>
        : <ul className="links">{found.map(p => <li key={p.id}><button className="plain" onClick={() => setOpen(p.id)}>{p.title}</button></li>)}</ul>}
    </section>
  )
}
