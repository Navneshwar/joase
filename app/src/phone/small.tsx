import { useEffect, useRef, useState, useSyncExternalStore } from 'react'

const small = matchMedia('(max-width: 760px), (max-height: 480px)')
/** A phone screen, upright or turned. */
export const useSmall = () => useSyncExternalStore(f => { small.addEventListener('change', f); return () => small.removeEventListener('change', f) }, () => small.matches)

/** True while the phone's keyboard is open. It takes a third of the height or more, and a closed one can leave the cursor behind. */
export function useKeyboard() {
  const [open, setOpen] = useState(false)
  useEffect(() => {
    let wide = innerWidth, tall = innerHeight
    const f = () => { if (innerWidth !== wide) { wide = innerWidth; tall = innerHeight } tall = Math.max(tall, innerHeight); setOpen(innerHeight < tall - 150) }
    addEventListener('resize', f)
    return () => removeEventListener('resize', f)
  }, [])
  return open
}

/** One thumb-wide line of choices. On a phone the 3D worlds are too small to write every name into them. */
export function Strip({ items, value, onPick, label }: { items: { id: string; title: string; note?: string }[]; value?: string; onPick: (id: string) => void; label: string }) {
  const box = useRef<HTMLDivElement>(null)
  useEffect(() => { const el = box.current, on = el?.querySelector<HTMLElement>('[aria-pressed=true]'); if (el && on) el.scrollLeft = on.offsetLeft - (el.clientWidth - on.offsetWidth) / 2 }, [value])
  return <div className="strip" role="group" aria-label={label} ref={box}>{items.map(x => <button key={x.id} aria-pressed={x.id === value} onClick={() => onPick(x.id)}>{x.title}{x.note && <small>{x.note}</small>}</button>)}</div>
}
