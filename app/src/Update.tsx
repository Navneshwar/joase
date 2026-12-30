import { useState } from 'react'
import { version } from '../src-tauri/tauri.conf.json'
import { openLink } from './link'
import { CAN_UPDATE, update } from './newer'

/** The only place that can start an update. */
export function Update() {
  const [now, setNow] = useState<{ text: string; share?: number; busy?: boolean; wrong?: boolean }>({ text: '' })
  if (!CAN_UPDATE) return null
  const start = async () => {
    try {
      await update((text, share) => setNow({ text, share, busy: true }))
      setNow({ text: `You have the newest version, ${version}.` })
    } catch (e) { setNow({ text: e instanceof Error ? e.message : String(e), wrong: true }) }
  }
  return (
    <fieldset><legend>Updates</legend>
      <p>You have JOASE {version}. JOASE looks for a new version only when you press this button. Your progress stays.</p>
      <div className="row">
        <button className="main" disabled={now.busy} onClick={start}>Update JOASE</button>
        <button onClick={() => openLink('https://navneshwar.github.io/joase/#new').catch(() => {})}>See what is new</button>
      </div>
      <p role="status" className={now.wrong ? 'wrong' : undefined}>{now.text}</p>
      {now.busy && now.share !== undefined && <progress value={now.share} aria-label="Download" />}
    </fieldset>
  )
}
