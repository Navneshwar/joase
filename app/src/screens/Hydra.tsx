import { useEffect, useState } from 'react'
import { api, type ProblemRow } from '../api'
import type { Go, Say } from '../App'
import { useTrack } from '../camps'
import { LEVEL, Switch, TRACKS } from '../ProblemList'

interface Monster { label: string; title: string; cure: string; times: number; cut: number }
interface Lair { heads: number; foe: Monster | null; waiting: Monster[]; beaten: Monster[]; hunt: ProblemRow[]; first: ProblemRow[] }

/** Where each neck ends: x, y and how far the head turns. The outer heads go first, the one in the middle last. */
const NECKS = [[34, 92, -30], [226, 92, 30], [78, 50, -14], [182, 50, 14], [130, 30, 0]] as const

/** A hydra with one head for each solved question that is still missing. */
function Beast({ heads, cut, name }: { heads: number; cut: number; name: string }) {
  return (
    <svg className="hydra" viewBox="0 0 260 220" role="img" aria-label={`The hydra ${name}: ${heads - cut} of ${heads} heads are left`}>
      {NECKS.map(([x, y, turn], i) => {
        const alive = i >= cut
        // A cut neck ends half way and wears a bandage.
        const [ex, ey] = alive ? [x, y] : [130 + (x - 130) * .55, 178 + (y - 178) * .55]
        return (
          <g key={i} className={alive ? 'alive' : 'cut'}>
            <path d={`M130 184Q${130 + (x - 130) * .2} ${120 + (y - 30) * .3} ${ex} ${ey}`} className="neck" />
            {alive
              ? <g transform={`translate(${x} ${y}) rotate(${turn})`}>
                  <path d="M-19-4-26-20-11-14ZM19-4 26-20 11-14Z" className="horn" />
                  <path d="M-21-4C-21-19 21-19 21-4 21 9 13 25 0 25S-21 9-21-4Z" className="skin" />
                  <circle cx="-8" cy="-2" r="4.5" className="eye" /><circle cx="8" cy="-2" r="4.5" className="eye" /><circle cx="-7" cy="-1" r="2" /><circle cx="7" cy="-1" r="2" />
                  <path d="M-10 13 0 17 10 13" className="mouth" />
                </g>
              : <circle cx={ex} cy={ey} r="12" className="bandage" />}
          </g>
        )
      })}
      <path d="M52 214C52 172 92 160 130 160S208 172 208 214Z" className="skin" />
      <path d="M96 214C96 190 112 180 130 180S164 190 164 214Z" className="belly" />
    </svg>
  )
}

export function Hydra({ go, say }: { go: Go; say: Say }) {
  const [track, setTrack] = useTrack(), [lair, setLair] = useState<Lair | null>(null)
  useEffect(() => { let current = true; api<Lair>(`/hydra?track=${track}`).then(l => { if (current) setLair(l) }).catch(e => say(null, e.message)); return () => { current = false } }, [track])
  if (!lair) return <p className="loading">Something moves in the dark.</p>
  const { foe, heads } = lair, left = foe ? heads - foe.cut : 0
  return (
    <>
      <p>This monster is made of the mistake you make most often. It has {heads} heads. Every question you solve cleanly that could cause this mistake cuts off one. Make the mistake again, and all heads grow back.</p>
      <div><Switch label="Language" value={track} options={TRACKS} onChange={setTrack} /></div>
      {foe ? (
        <section className="sheet fight">
          <Beast heads={heads} cut={foe.cut} name={foe.title} />
          <div>
            <h2>{foe.title}</h2>
            <p>{left === heads ? 'All heads are awake.' : `${foe.cut} ${foe.cut === 1 ? 'head is' : 'heads are'} gone, ${left} to go.`} This mistake happened to you {foe.times === 1 ? 'once' : `${foe.times} times`}.</p>
            <p><strong>Your weapon:</strong> {foe.cure}</p>
          </div>
          {/* First the questions where it happened. After them, every other one costs a head. */}
          {[[lair.first, 'Here it happened. Solve this first, then the heads stay off.'], [lair.first.length ? [] : lair.hunt, 'Questions that cut off a head']].map(([rows, title]) => rows.length > 0 && <div key={title as string} className="wide"><h3>{title as string}</h3>
            <ul className="problems">{(rows as ProblemRow[]).map(p => <li key={p.id}><button onClick={() => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })}><span>{p.title}</span><small>{LEVEL[p.difficulty]}</small></button></li>)}</ul></div>)}
        </section>
      ) : (
        <section className="sheet"><h2>{lair.beaten.length ? 'The lair is empty' : 'No monster yet'}</h2><p>{lair.beaten.length ? 'You have defeated every hydra. Stay careful: they come back with the next mistake.' : 'JOASE has not seen a mistake it can name. Solve some questions, and your own hydra will hatch.'}</p>
          <div><button className="main" onClick={() => go({ screen: 'today' })}>Start today’s practice</button></div></section>
      )}
      {lair.waiting.length > 0 && <><h2>More are waiting</h2><ul className="problems">{lair.waiting.map(m => <li key={m.label} className="trophy"><span>{m.title}</span><small>{heads - m.cut} of {heads} heads left</small></li>)}</ul></>}
      {lair.beaten.length > 0 && <><h2>Defeated</h2><ul className="problems">{lair.beaten.map(m => <li key={m.label} className="trophy"><span>{m.title}</span><small className="solved">All heads are off</small></li>)}</ul></>}
    </>
  )
}
