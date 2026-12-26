import { useState } from 'react'
import type { State, Track } from './api'

export interface Camp { id: string; title: string; available: boolean; gold: boolean; solved: number; total: number; progress: number }

/** Python or SQL. The choice is shared by all pages and remembered. */
export function useTrack(first?: Track): [Track, (t: Track) => void] {
  const [track, setTrack] = useState<Track>(() => first ?? (localStorage.getItem('joase.track') === 'sql' ? 'sql' : 'python'))
  return [track, t => { localStorage.setItem('joase.track', t); setTrack(t) }]
}
/** The next camp that is not gold yet. */
export const nextCamp = (camps: Camp[]) => (camps.find(c => !c.gold) ?? camps[camps.length - 1]).id

export const campsOf = (state: State, track: Track): Camp[] => state.topics.filter(t => t.track === track).map(t => ({ ...t, progress: t.total ? t.solved / t.total : 0 }))
