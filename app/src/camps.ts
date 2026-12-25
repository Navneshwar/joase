import type { State } from './api'

export interface Camp { id: string; title: string; available: boolean; gold: boolean; solved: number; total: number; progress: number }

export const campsOf = (state: State): Camp[] => state.topics.map(t => ({ ...t, progress: t.total ? t.solved / t.total : 0 }))
