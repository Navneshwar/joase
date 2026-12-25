const inline = (text: string) => text.split(/(`[^`]+`)/).map((part, i) => (part.startsWith('`') && part.length > 2 ? <code key={i}>{part.slice(1, -1)}</code> : part))

/** Shows our own lesson text: paragraphs, "- " lists, `code` and ``` blocks. */
export function Prose({ text }: { text: string }) {
  return (
    <div className="prose">
      {text.split(/```(?:python)?\n?/).map((chunk, i) => i % 2
        ? <pre key={i}><code>{chunk.trimEnd()}</code></pre>
        : chunk.split(/\n\s*\n/).filter(p => p.trim()).map((p, k) => {
          const lines = p.trim().split('\n')
          return lines.every(l => /^[-*] /.test(l.trim()))
            ? <ul key={`${i}.${k}`}>{lines.map((l, n) => <li key={n}>{inline(l.trim().slice(2))}</li>)}</ul>
            : <p key={`${i}.${k}`}>{inline(lines.join(' '))}</p>
        }))}
    </div>
  )
}
