import { useEffect, useState } from 'react'
import { modelState, shell, type ModelState } from './shell'

const size = (bytes: number) => bytes >= 1e9 ? `${(bytes / 1e9).toFixed(1)} GB` : `${Math.round(bytes / 1e6)} MB`


/** Asks the phone once a second, for the download goes on outside of the page. */
function useModel() {
  const [m, setM] = useState<ModelState | null>(modelState)
  useEffect(() => { const t = setInterval(() => setM(modelState()), 1000); return () => clearInterval(t) }, [])
  return [m, setM] as const
}

/** The AI on this phone: download it, watch it arrive, or remove it. */
export function Model({ ready }: { ready?: () => void }) {
  const [m, setM] = useModel(), [sure, setSure] = useState(false)
  useEffect(() => { if (m?.state === 'ready') ready?.() }, [m?.state])
  if (!m) return <p className="soft">The AI helper needs the Android app. In a browser you get written hints, and everything else works the same.</p>
  if (m.state === 'loading') return <div className="model"><p role="status">{m.note || 'Downloading. You can close JOASE, the download goes on.'}</p><progress max={m.total} value={m.done} aria-label="Download" /><p className="soft">{size(m.done)} of {size(m.total)}</p><button onClick={() => shell!.dropModel()}>Cancel the download</button></div>
  if (m.state === 'checking') return <p role="status">Checking that the file arrived complete.</p>
  if (m.state === 'ready') return <div className="model"><p>The AI is on this phone and works without internet. The first answer after a start takes longer.</p>{sure ? <div className="row"><button className="danger" onClick={() => { shell!.dropModel(); setSure(false) }}>Yes, remove it</button><button onClick={() => setSure(false)}>Keep it</button></div> : <button onClick={() => setSure(true)}>Remove the AI and free {size(m.total)}</button>}</div>
  return (
    <div className="model">
      <p>{m.state === 'broken' ? m.note : `The AI explains code, makes questions from your notes and talks with you. It is a ${size(m.total)} download, so use Wi-Fi. After that it needs no internet.`}</p>
      {m.free < m.total * 1.1 && <p className="wrong">Only {size(m.free)} are free on this phone. Make some room first.</p>}
      <button className="main" disabled={m.free < m.total * 1.1} onClick={() => { shell!.fetchModel(); setM(modelState()) }}>{m.state === 'broken' ? 'Download it again' : 'Download the AI'}</button>
    </div>
  )
}

/** Shown once, at the first start on a phone. */
export function Welcome() {
  const [open, setOpen] = useState(() => !!shell && !localStorage.getItem('joase.welcome') && modelState()?.state === 'none'), [m] = useModel()
  if (!open) return null
  const close = () => { localStorage.setItem('joase.welcome', 'done'); setOpen(false) }
  return (
    <div className="welcome" role="dialog" aria-modal="true" aria-labelledby="welcome">
      <h2 id="welcome">Give the knight a brain?</h2>
      <Model ready={close} />
      <button className="plain" onClick={close}>{m?.state === 'loading' ? 'Start practising meanwhile' : 'Not now. You find it in Settings.'}</button>
    </div>
  )
}
