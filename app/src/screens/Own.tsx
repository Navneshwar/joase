import { useEffect, useState, type FormEvent } from 'react'
import { api, type ProblemRow } from '../api'
import type { Go, Say } from '../App'

const EMPTY = { title: '', link: '', statement: '', code: '', tests: '', any_order: false }
const WORD = { new: 'New', tried: 'Tried', solved: 'Solved', due: 'Due for review' }

export function Own({ go, say }: { go: Go; say: Say }) {
  const [rows, setRows] = useState<ProblemRow[] | null>(null), [adding, setAdding] = useState(false)
  const [form, setForm] = useState(EMPTY), [error, setError] = useState(''), [busy, setBusy] = useState(false), [sure, setSure] = useState('')
  const load = () => api<ProblemRow[]>('/own').then(setRows).catch(e => say(null, e.message))
  useEffect(() => { load() }, [])
  const set = (part: Partial<typeof EMPTY>) => setForm(f => ({ ...f, ...part }))
  const add = async (e: FormEvent) => {
    e.preventDefault()
    if (busy) return
    setBusy(true); setError('')
    try { const { id } = await api<{ id: string }>('/own', 'POST', form); go({ screen: 'solve', problem: id, review: false }) }
    catch (x) { setError((x as Error).message); setBusy(false) }
  }
  const remove = (id: string) => sure === id ? api(`/own/${id}`, 'DELETE').then(() => { setSure(''); load() }).catch(e => say(null, e.message)) : setSure(id)
  return (
    <div className="page">
      <h1>My problems</h1>
      <p>Bring a problem from anywhere. JOASE runs your code, replays it in 3D and remembers your mistakes, just like the built-in ones.</p>
      {!adding && <div><button className="main" onClick={() => setAdding(true)}>Add a problem</button></div>}
      {adding && (
        <form className="add" onSubmit={add}>
          <label>The question <small>Select the whole question on LeetCode, from its title to the constraints, and paste it here. JOASE finds the examples and turns them into tests.</small>
            <textarea className="words" required rows={8} maxLength={40000} placeholder={'1. Title\nEasy\nWhat the question asks\n\nExample 1:\nInput: nums = [2,7], target = 9\nOutput: [0,1]\n\nConstraints:\n2 <= nums.length'} value={form.statement} onChange={e => set({ statement: e.target.value })} /></label>
          <label>The Python code it starts with <small>Copy it from LeetCode's editor with Python3 selected.</small>
            <textarea required rows={3} spellCheck={false} placeholder={'class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:'} value={form.code} onChange={e => set({ code: e.target.value })} /></label>
          <label>More tests, one per line <small>Optional, but two examples miss many mistakes. Add small and tricky cases, such as an empty list.</small>
            <textarea rows={3} spellCheck={false} placeholder={'twoSum([3, 3], 6) == [0, 1]'} value={form.tests} onChange={e => set({ tests: e.target.value })} /></label>
          <label>Title <small>Optional if the pasted question has one</small><input maxLength={120} value={form.title} onChange={e => set({ title: e.target.value })} /></label>
          <label>Link to the original <small>Optional</small><input type="url" placeholder="https://" value={form.link} onChange={e => set({ link: e.target.value })} /></label>
          <label className="check"><input type="checkbox" checked={form.any_order} onChange={e => set({ any_order: e.target.checked })} />The answer is a list, and its order does not matter</label>
          {error && <p className="wrong" role="alert">{error}</p>}
          <div className="row"><button className="main" disabled={busy}>Add and solve</button><button type="button" onClick={() => { setAdding(false); setError('') }}>Cancel</button></div>
          <p className="soft">Works with numbers, text, lists, linked lists and binary trees. Problems that ask you to design a whole class are not supported yet.</p>
        </form>
      )}
      {rows?.length === 0 && !adding && <p>None yet. Add the next one you get stuck on.</p>}
      <ul className="problems own-list">{rows?.map(p => (
        <li key={p.id}>
          <button onClick={() => go({ screen: 'solve', problem: p.id, review: p.status === 'due' })}><span>{p.title}</span><small className={`status ${p.status}`}>{WORD[p.status]}</small></button>
          <button onClick={() => remove(p.id)} aria-label={`Delete ${p.title}`}>{sure === p.id ? 'Delete for good?' : 'Delete'}</button>
        </li>
      ))}</ul>
    </div>
  )
}
