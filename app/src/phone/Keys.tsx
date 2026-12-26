import { indentLess, insertNewlineAndIndent, redo, undo } from '@codemirror/commands'
import { indentUnit } from '@codemirror/language'
import type { EditorView } from '@codemirror/view'

/** [what the key shows, text before the cursor, text after it] */
type Key = [string, string, string?]
const PYTHON: Key[] = [['( )', '(', ')'], ['[ ]', '[', ']'], [':', ':'], ['=', '='], ['_', '_'], ['" "', '"', '"'], ['.', '.'], [',', ','], ['+', '+'], ['-', '-'], ['*', '*'], ['/', '/'], ['<', '<'], ['>', '>'], ['{ }', '{', '}'], ['!=', '!='], ['%', '%'], ['#', '# ']]
const SQL: Key[] = [['SELECT', 'SELECT '], ['FROM', 'FROM '], ['WHERE', 'WHERE '], ['( )', '(', ')'], [',', ', '], ['.', '.'], ['*', '*'], ['=', ' = '], ["' '", "'", "'"], ['JOIN', 'JOIN '], ['ON', 'ON '], ['GROUP BY', 'GROUP BY '], ['ORDER BY', 'ORDER BY '], ['<', ' < '], ['>', ' > '], ['_', '_'], ['AS', 'AS ']]

const Shift = ({ path }: { path: string }) => <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={path} /></svg>

/** The signs that a phone keyboard hides two taps deep. */
export function Keys({ view, lang }: { view: () => EditorView | null; lang: 'python' | 'sql' }) {
  const act = (f: (v: EditorView) => void) => ({ onPointerDown: (e: React.PointerEvent) => e.preventDefault(), onClick: () => { const v = view(); if (v) { f(v); v.focus() } } })
  const put = (before: string, after = '') => act(v => {
    const { from, to } = v.state.selection.main, inside = v.state.sliceDoc(from, to)
    v.dispatch({ changes: { from, to, insert: before + inside + after }, selection: { anchor: from + before.length + inside.length }, userEvent: 'input', scrollIntoView: true })
  })
  const step = (by: number) => act(v => v.dispatch({ selection: { anchor: Math.max(0, Math.min(v.state.doc.length, v.state.selection.main.head + by)) }, scrollIntoView: true }))
  return (
    <div className="keys" role="toolbar" aria-label="Code keys">
      <button type="button" aria-label="Indent" {...act(v => v.dispatch(v.state.replaceSelection(v.state.facet(indentUnit))))}><Shift path="M4 5h16M11 10h9M11 14h9M4 19h16M4 9l3.5 3L4 15" /></button>
      <button type="button" aria-label="Indent less" {...act(v => indentLess(v))}><Shift path="M4 5h16M11 10h9M11 14h9M4 19h16M7.5 9 4 12l3.5 3" /></button>
      <button type="button" aria-label="Cursor left" {...step(-1)}>◀</button>
      <button type="button" aria-label="Cursor right" {...step(1)}>▶</button>
      {(lang === 'sql' ? SQL : PYTHON).map(([name, before, after]) => <button type="button" key={name} {...put(before, after)}>{name}</button>)}
      <button type="button" aria-label="New line" {...act(v => insertNewlineAndIndent(v))}>↵</button>
      <button type="button" aria-label="Undo" {...act(v => undo(v))}>↶</button>
      <button type="button" aria-label="Redo" {...act(v => redo(v))}>↷</button>
    </div>
  )
}
