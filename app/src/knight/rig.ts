import type * as T from 'three'
import type { Move } from '../api'

/** Every knight, toy or realistic, offers the same six moves. */
export interface KnightRig { scene: T.Scene; cam: T.PerspectiveCamera; play(move: Move): void; update(dt: number): void }
