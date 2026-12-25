import { autocompletion } from '@codemirror/autocomplete'
import { indentWithTab } from '@codemirror/commands'
import { python } from '@codemirror/lang-python'
import { indentUnit } from '@codemirror/language'
import { EditorState, StateEffect, StateField } from '@codemirror/state'
import { Decoration, EditorView, keymap, type DecorationSet } from '@codemirror/view'
import { basicSetup } from 'codemirror'
import { useEffect, useRef } from 'react'

const setMark = StateEffect.define<{ line: number; bad: boolean } | null>()
const marks = StateField.define<DecorationSet>({
  create: () => Decoration.none,
  update(value, tr) {
    value = tr.docChanged ? Decoration.none : value
    for (const e of tr.effects) if (e.is(setMark)) {
      const m = e.value
      value = m && m.line >= 1 && m.line <= tr.state.doc.lines
        ? Decoration.set([Decoration.line({ class: m.bad ? 'line-bad' : 'line-now' }).range(tr.state.doc.line(m.line).from)])
        : Decoration.none
    }
    return value
  },
  provide: f => EditorView.decorations.from(f),
})

interface Props { code: string; onChange?: (code: string) => void; onRun?: () => void; line?: number | null; bad?: boolean; label: string }

export function Editor({ code, onChange, onRun, line = null, bad = false, label }: Props) {
  const host = useRef<HTMLDivElement>(null), view = useRef<EditorView | null>(null), live = useRef({ onChange, onRun })
  live.current = { onChange, onRun }
  useEffect(() => {
    const v = view.current = new EditorView({
      parent: host.current!,
      state: EditorState.create({
        doc: code,
        extensions: [
          keymap.of([{ key: 'Mod-Enter', run: () => { live.current.onRun?.(); return true } }, indentWithTab]),
          basicSetup, python(), autocompletion({ activateOnTyping: false }), indentUnit.of('    '), marks,
          EditorView.contentAttributes.of({ 'aria-label': label }),
          EditorState.readOnly.of(!onChange), EditorView.editable.of(!!onChange),
          EditorView.updateListener.of(u => { if (u.docChanged) live.current.onChange?.(u.state.doc.toString()) }),
        ],
      }),
    })
    return () => v.destroy()
    // The editor owns its text after the first render; a new problem mounts a new editor.
  }, [])
  useEffect(() => { view.current?.dispatch({ effects: setMark.of(line ? { line, bad } : null) }) }, [line, bad])
  return <div className="editor" ref={host} />
}
