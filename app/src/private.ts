/** What the learner typed and that lives only in this window's storage. Part of a saved copy, and gone after "delete everything". */
const KEYS = { unsaved_note: 'joase.note', unsaved_question: 'joase.form', scratch_python: 'joase.scratch.python', scratch_sql: 'joase.scratch.sql', scratch_input: 'joase.scratch.input' }

export const typed = () => Object.fromEntries(Object.entries(KEYS).map(([name, key]) => [name, localStorage.getItem(key) ?? '']))
export function putBack(data: Record<string, unknown>) {
  for (const [name, key] of Object.entries(KEYS)) { const text = data[name]; if (typeof text === 'string' && text) localStorage.setItem(key, text); else localStorage.removeItem(key) }
}
