import { useState } from 'react'
import { api, type Settings, type State } from '../api'
import type { Say } from '../App'

const KNIGHTS: [Settings['knight'], string, string][] = [['milanese', 'Milanese', 'Smooth steel, red cape'], ['gothic', 'Gothic', 'Fluted and elegant'], ['traveller', 'Travelling', 'Worn by the road'], ['toy', 'Toy', 'Gold and green']]
const AI = {
  ready: 'The AI is ready. It runs only on this PC.',
  no_ollama: 'The AI is not running, so I use written hints. Everything else works. If it is on an external drive, plug it in and open JOASE again.',
  no_model: 'The AI models are not installed, so I use written hints. Everything else works.',
  off: 'The AI is turned off, so I use written hints.',
}

export function SettingsPage({ state, say, change, refresh }: { state: State; say: Say; change: (part: Partial<Settings>) => void; refresh: () => void }) {
  const s = state.settings, [sure, setSure] = useState(false)
  const save = async () => {
    try {
      const url = URL.createObjectURL(new Blob([JSON.stringify(await api('/export'), null, 2)], { type: 'application/json' }))
      Object.assign(document.createElement('a'), { href: url, download: 'joase-my-data.json' }).click()
      setTimeout(() => URL.revokeObjectURL(url), 10_000)
      say('cheer', 'Your data is saved as joase-my-data.json.')
    } catch (e) { say(null, (e as Error).message) }
  }
  return (
    <div className="page">
      <h1>Settings</h1>
      <fieldset><legend>Your knight</legend>
        <div className="choices">{KNIGHTS.map(([id, name, about]) => <label key={id}><input type="radio" name="knight" checked={s.knight === id} onChange={() => { change({ knight: id }); say('cheer', 'Reporting for duty.') }} /><strong>{name}</strong><span>{about}</span></label>)}</div>
        <p className="soft">These are simple versions. The realistic models replace the first three once their files are added.</p>
        <label>Size <select value={s.knight_size} onChange={e => change({ knight_size: e.target.value as Settings['knight_size'] })}><option value="large">Large</option><option value="small">Small</option><option value="hidden">Hidden, words only</option></select></label>
      </fieldset>
      <fieldset><legend>Display</legend>
        <label><input type="checkbox" checked={s.reduced_motion} onChange={e => change({ reduced_motion: e.target.checked })} /> Less motion</label>
        <label>3D quality <select value={s.quality} onChange={e => change({ quality: e.target.value as Settings['quality'] })}><option value="high">High</option><option value="low">Low, saves battery</option></select></label>
      </fieldset>
      <fieldset><legend>AI helper</legend>
        <label><input type="checkbox" checked={s.ai} onChange={e => change({ ai: e.target.checked })} /> Use the AI for hints, reminders and questions</label>
        <p className="soft">{AI[state.ai.status]}</p>
      </fieldset>
      <fieldset><legend>Your data</legend>
        <p>Your code and history stay on this PC. Code you run here has the same access to your files as any program you start, so only run code you trust.</p>
        <div className="row">
          <button onClick={save}>Save a copy</button>
          {sure
            ? <><button className="danger" onClick={() => api('/data', 'DELETE', { confirm: true }).then(() => { setSure(false); refresh(); say('point', 'Your progress and your own problems are deleted.') }).catch(e => say(null, e.message))}>Yes, delete everything for good</button><button onClick={() => setSure(false)}>Keep it</button></>
            : <button onClick={() => setSure(true)}>Delete my progress and problems</button>}
        </div>
      </fieldset>
    </div>
  )
}
