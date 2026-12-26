import type { Data, Table } from './api'

const show = (v: unknown) => (v === null || v === undefined ? <em>NULL</em> : String(v))

export function Rows({ caption, columns, rows, total }: { caption?: string; columns: string[]; rows: unknown[][]; total?: number }) {
  return (
    <div className="table">
      <table>
        {caption && <caption>{caption}</caption>}
        <thead><tr>{columns.map((c, i) => <th key={i} scope="col">{c}</th>)}</tr></thead>
        <tbody>{rows.map((row, i) => <tr key={i}>{row.map((v, k) => <td key={k}>{show(v)}</td>)}</tr>)}</tbody>
      </table>
      {rows.length === 0 && <p className="soft">No rows</p>}
      {total !== undefined && total > rows.length && <p className="soft">and {total - rows.length} more rows</p>}
    </div>
  )
}

/** The tables of one example, with their real names and columns. */
export const Tables = ({ tables, data }: { tables: Table[]; data: Data }) => <>{tables.map(t => <Rows key={t.name} caption={t.name} columns={t.columns.map(c => c[0])} rows={(data[t.name] ?? []).slice(0, 20)} total={data[t.name]?.length} />)}</>

export const Schema = ({ tables }: { tables: Table[] }) => (
  <ul className="schema">{tables.map(t => <li key={t.name}><strong>{t.name}</strong> <code>{t.columns.map(c => `${c[0]} ${c[1]}`).join(', ')}</code>{t.note && <span className="soft"> {t.note.replaceAll('`', '')}</span>}</li>)}</ul>
)
