import { useState, type ChangeEvent } from 'react'
import { api, type Settings, type State } from '../api'
import type { Say } from '../App'
import { download } from '../download'
import { PHONE } from '../phone/host'
import { Model } from '../phone/Model'
import { putBack, typed } from '../private'
import { Update } from '../Update'
import { openLink } from '../link'
import { forgetTalk } from './Hang'

const KNIGHTS: [Settings['knight'], string, string][] = [['milanese', 'Milanese', 'Smooth steel, red cape'], ['gothic', 'Gothic', 'Fluted and elegant'], ['traveller', 'Travelling', 'Worn by the road'], ['toy', 'Toy', 'Gold and green']]
const AI = {
  ready: 'The AI is ready. It runs only on this device.',
  no_ollama: 'The AI is not running, so I use written hints. Everything else works. If it is on an external drive, plug it in and open JOASE again.',
  no_model: 'The AI models are not installed, so I use written hints. Everything else works.',
  off: 'The AI is turned off, so I use written hints.',
}

export function SettingsPage({ state, say, change, refresh }: { state: State; say: Say; change: (part: Partial<Settings>) => void; refresh: () => void }) {
  const s = state.settings, [sure, setSure] = useState(false), [licences, setLicences] = useState('')
  const save = async () => {
    try {
      download(JSON.stringify({ ...(await api<object>('/export')), ...typed() }, null, 2), 'application/json', 'joase-my-data.json')
      say('cheer', 'Your data is in your Downloads folder, as joase-my-data.json.')
    } catch (e) { say(null, (e as Error).message) }
  }
  const [copy, setCopy] = useState<{ name: string; data: Record<string, unknown> } | null>(null)
  const choose = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    try { setCopy({ name: file.name, data: JSON.parse(await file.text()) }) } catch { say('block', 'This file is not a saved copy of JOASE.') }
  }
  const restore = async () => {
    if (!copy) return
    try {
      const r = await api<{ solved: number }>('/restore', 'POST', { confirm: true, data: copy.data })
      putBack(copy.data)
      forgetTalk(); setCopy(null); refresh(); say('cheer', `Welcome back. ${r.solved} solved questions are here again.`)
    } catch (x) { say('block', (x as Error).message) }
  }
  const notebook = async () => { try { download(await api<string>('/notebook', 'GET', undefined, true), 'text/html', 'joase-notebook.html'); say('cheer', 'Your notebook is in your Downloads folder, as joase-notebook.html. Open it and print it, if you like.') } catch (e) { say(null, (e as Error).message) } }
  return (
    <div className="page">
      <h1>Settings</h1>
      <fieldset><legend>Your knight</legend>
        <div className="choices">{KNIGHTS.map(([id, name, about]) => <label key={id}><input type="radio" name="knight" checked={s.knight === id} onChange={() => { change({ knight: id }); say('cheer', 'Reporting for duty.') }} /><strong>{name}</strong><span>{about}</span></label>)}</div>
        <label>Size <select value={s.knight_size} onChange={e => change({ knight_size: e.target.value as Settings['knight_size'] })}><option value="large">Large</option><option value="small">Small</option><option value="hidden">Hidden, words only</option></select></label>
      </fieldset>
      <fieldset><legend>Display</legend>
        <label><input type="checkbox" checked={s.reduced_motion} onChange={e => change({ reduced_motion: e.target.checked })} /> Less motion</label>
        <label>3D quality <select value={s.quality} onChange={e => change({ quality: e.target.value as Settings['quality'] })}><option value="high">High</option><option value="low">Low, saves battery</option></select></label>
        <label>Size of the code <select value={s.code_size} onChange={e => change({ code_size: Number(e.target.value) })}>{[13, 14, 15, 16, 18, 20, 22].map(n => <option key={n}>{n}</option>)}</select></label>
      </fieldset>
      <fieldset><legend>Practice</legend>
        <label>Problems a day <select value={s.goal} onChange={e => change({ goal: Number(e.target.value) })}>{[1, 2, 3, 4, 5, 6, 8, 10].map(n => <option key={n}>{n}</option>)}</select></label>
      </fieldset>
      <fieldset><legend>AI helper</legend>
        <label><input type="checkbox" checked={s.ai} onChange={e => change({ ai: e.target.checked })} /> Use the AI for hints, reminders and questions</label>
        {PHONE ? <Model ready={refresh} /> : <p className="soft">{AI[state.ai.status]}</p>}
      </fieldset>
      <fieldset><legend>Your data</legend>
        <p>{PHONE ? 'Your code and history stay on this device. If you remove JOASE they are gone, so save a copy now and then.' : 'Your code and history stay on this PC. Code you run here has the same access to your files as any program you start, so only run code you trust.'}</p>
        <div className="row">
          <button onClick={notebook}>Save my notebook</button>
          <button onClick={save}>Save a copy</button>
          <label className="file">Load a copy<input type="file" accept=".json,application/json" onChange={choose} /></label>
          {sure
            ? <><button className="danger" onClick={() => api('/data', 'DELETE', { confirm: true }).then(() => { putBack({}); forgetTalk(); setSure(false); refresh(); say('point', 'Everything about you is deleted, the safety copies too.') }).catch(e => say(null, e.message))}>Yes, delete everything for good</button><button onClick={() => setSure(false)}>Keep it</button></>
            : <button onClick={() => setSure(true)}>Delete my progress and problems</button>}
        </div>
        {copy && <div role="alert" className="row"><p>Load {copy.name}? It replaces everything you have now. {PHONE ? "Save a copy of the present state first, if you still need it." : "JOASE keeps a safety copy of the present state in its data folder."}</p><button className="danger" onClick={restore}>Yes, replace it</button><button onClick={() => setCopy(null)}>Cancel</button></div>}
        <p className="soft">The notebook holds every question you solved, with your code and your notes. A copy holds everything and can be loaded again, also on another device: the phone app and the PC app read the same copy.</p>
      </fieldset>
      <Update />
      <fieldset><legend>Privacy</legend>
        <p>JOASE collects no personal data. It has no accounts, no tracking and no advertising. It goes online only when you press “Update JOASE”{PHONE ? ', download the AI' : ''} or open a link. The AI runs on this device, its answers are written by a machine and can be wrong.</p>
        <div className="row"><button onClick={() => openLink('https://github.com/Navneshwar/joase/blob/main/PRIVACY.md').catch(e => say(null, e.message))}>Read all about privacy</button></div>
      </fieldset>
      <fieldset><legend>Licences</legend>
        <p>JOASE is free and open source, under the MIT licence. The 68 questions adapted from the CSES Problem Set by Antti Laaksonen and others are under CC BY-NC-SA 4.0, so they may not be sold. JOASE is not connected with LeetCode, NeetCode, DataLemur, GeeksforGeeks, HackerRank or CSES. All names belong to their owners.</p>
        {licences
          ? <pre tabIndex={0} aria-label="Licences of the software in JOASE" style={{ maxHeight: 360 }}>{licences}</pre>
          : <div className="row"><button onClick={() => import('../../licenses.txt?raw').then(m => setLicences(m.default)).catch(e => say(null, e.message))}>Show the licences of the software in JOASE</button></div>}
      </fieldset>
    </div>
  )
}
