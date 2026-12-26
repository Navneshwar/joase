import { useEffect, useMemo, useState } from 'react'
import { api, type Mistake, type State } from '../api'
import type { Go, Say } from '../App'
import { Switch } from '../ProblemList'
import { Strip, useSmall } from '../phone/small'
import { storeroom } from '../three/storeroom'
import { WorldView } from '../three/WorldView'
import { Progress } from './Progress'

const PAGES = [['mistakes', 'Mistakes'], ['progress', 'Progress']] as const

export function Journal({ state, go, say, still }: { state: State; go: Go; say: Say; still: boolean }) {
  const [mistakes, setMistakes] = useState<Mistake[] | null>(null), [types, setTypes] = useState<{ id: string; title: string }[]>([]), [picked, setPicked] = useState(''), [page, setPage] = useState<'mistakes' | 'progress'>('mistakes')
  const world = useMemo(() => storeroom(mistakes ?? []), [mistakes])
  const small = useSmall()
  const load = () => api<{ mistakes: Mistake[] }>('/journal').then(j => setMistakes(j.mistakes.filter(m => m.attempts.length).sort((a, b) => b.count - a.count))).catch(e => say(null, e.message))
  useEffect(() => { load(); api<{ id: string; title: string }[]>('/mistake-types').then(setTypes).catch(() => {}) }, [])
  const change = (path: string, method: string, body?: unknown) => api(path, method, body).then(load).catch(e => say(null, e.message))
  const m = mistakes?.find(x => x.type === picked) ?? mistakes?.[0]
  return (
    <>
      <WorldView world={world} label="Storeroom: one stack of crates per kind of mistake" selected={m?.type} onSelect={setPicked} still={still} quality={state.settings.quality} shift={[-0.06, 0]} />
      {small && page === 'mistakes' && !!mistakes?.length && <Strip label="Mistakes" items={mistakes.map(x => ({ id: x.type, title: x.title, note: String(x.count) }))} value={m?.type} onPick={setPicked} />}
      <section className="card wide">
        <Switch label="Page" value={page} options={PAGES} onChange={setPage} />
        <button className="plain" onClick={() => go({ screen: 'report' })}>My report: level and next steps</button>
        {page === 'progress' && <><h1>Your progress</h1><Progress state={state} go={go} say={say} /></>}
        {page === 'mistakes' && !m && mistakes && <><h1>No mistakes yet</h1><p>When a test fails, a crate appears here with your code inside. The more often you repeat a mistake, the taller its stack.</p></>}
        {page === 'mistakes' && m && (
          <>
            <h1>{m.title}</h1>
            <p>You made this mistake {m.count === 1 ? 'once' : `${m.count} times`}.{m.improving && ' It happened less this week than last week.'}</p>
            <p className="soft">It counts once per problem per day. If the name is wrong, change it below and your reminders will use the new one.</p>
            {m.attempts.map(a => (
              <details key={a.id} className="attempt" open={a === m.attempts[0]}>
                <summary>{a.problem}, {new Date(a.at).toLocaleDateString(undefined, { day: 'numeric', month: 'long' })}{a.later_passed && ', passed later'}</summary>
                {a.error && <p><code>{a.error}</code></p>}
                <pre><code>{a.code}</code></pre>
                <label>Kind of mistake <select value={m.type} onChange={e => change(`/attempts/${a.id}/label`, 'PATCH', { type: e.target.value })}>{types.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}</select></label>
                <button className="plain" onClick={() => change(`/attempts/${a.id}`, 'DELETE')}>Delete this attempt</button>
              </details>
            ))}
          </>
        )}
      </section>
    </>
  )
}
