// Builds engine.zip (Python packages and backend, compiled in advance for the phone) and content.zip (all questions and lessons).
// Run through tools/mobile.py. Usage: node engine.mjs <pyodide folder> <wheel folder> <staging folder> <target folder>
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'

const [pyodideDir, wheels, stage, out] = process.argv.slice(2)
const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, 'pyodide.mjs')).href)
const py = await loadPyodide({ indexURL: pyodideDir })
py.FS.mkdirTree('/lib/joase')
for (const name of readdirSync(wheels).filter(n => n.endsWith('.whl'))) py.unpackArchive(new Uint8Array(readFileSync(join(wheels, name))), 'zip', { extractDir: '/joase/site' })
py.FS.mkdirTree('/stage'); py.FS.mount(py.FS.filesystems.NODEFS, { root: stage }, '/stage')
const data = py.runPython(`
import compileall, shutil, zipfile, pathlib
shutil.copytree('/stage/backend', '/joase/site', dirs_exist_ok=True)
shutil.copytree('/stage/content', '/joase/content')
root = pathlib.Path('/joase')
for p in list(root.rglob('*')):
    if p.is_dir() and p.name in ('tests', 'testing', '__pycache__'): shutil.rmtree(p, ignore_errors=True)
# legacy: the .pyc stands beside its source, so the source is not needed. worker.py's tracing reads no backend source.
compileall.compile_dir('/joase/site', quiet=1, legacy=True, optimize=0)
for part, name in (('site', 'engine'), ('content', 'content')):
    with zipfile.ZipFile(f'/{name}.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted((root / part).rglob('*')):
            # LZMA makes the one big file a third smaller.
            if p.is_file() and p.suffix != '.py': z.write(p, p.relative_to(root), zipfile.ZIP_LZMA if p.stat().st_size > 5e6 else None)
'ok'
`)
for (const name of ['engine.zip', 'content.zip']) { writeFileSync(join(out, name), py.FS.readFile(`/${name}`)); console.log(data, name, readFileSync(join(out, name)).length) }
process.exit(0)
