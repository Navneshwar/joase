const inline = (text: string) => text.split(/(`[^`]+`|\*\*[^*\n]+\*\*)/).map((part, i) => part.startsWith('`') && part.length > 2 ? <code key={i}>{part.slice(1, -1)}</code> : part.startsWith('**') && part.length > 4 ? <strong key={i}>{part.slice(2, -2)}</strong> : part)
const BULLET = /^\s*(?:[-*•]|(\d+)[.)])\s+/

/** Neighbouring lines of the same sort: a list, a numbered list, or a paragraph. */
function groups(lines: string[]) {
  const out: { sort: 'ul' | 'ol' | 'p'; lines: string[] }[] = []
  for (const line of lines) {
    const m = BULLET.exec(line), sort = !m ? 'p' : m[1] ? 'ol' : 'ul', last = out.at(-1)
    // An indented line below a point still belongs to it.
    if (sort === 'p' && last && last.sort !== 'p' && /^\s/.test(line)) last.lines[last.lines.length - 1] += ` ${line.trim()}`
    else if (last?.sort === sort) last.lines.push(line.replace(BULLET, ''))
    else out.push({ sort, lines: [line.replace(BULLET, '')] })
  }
  return out
}

/** Shows lesson texts and answers of the AI: paragraphs, lists, `code`, **bold** and ``` blocks. */
export function Prose({ text }: { text: string }) {
  return (
    <div className="prose">
      {text.split(/```(?:python|py|sql)?[^\S\n]*\n?/).map((chunk, i) => i % 2
        ? <pre key={i}><code>{chunk.trimEnd()}</code></pre>
        : chunk.split(/\n\s*\n/).filter(p => p.trim()).flatMap((p, k) => groups(p.replace(/^\n+|\s+$/g, '').split('\n')).map((g, n) => {
          const key = `${i}.${k}.${n}`, points = g.lines.map((l, j) => <li key={j}>{inline(l.trim())}</li>)
          return g.sort === 'ul' ? <ul key={key}>{points}</ul> : g.sort === 'ol' ? <ol key={key}>{points}</ol> : <p key={key}>{inline(g.lines.map(l => l.trim()).join(' '))}</p>
        })))}
    </div>
  )
}
