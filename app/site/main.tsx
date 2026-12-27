import '@fontsource-variable/gabarito'
import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import pc from '../../docs/pictures/pc.webp'
import phone from '../../docs/pictures/phone.webp'
import replay from '../../docs/pictures/replay.webp'
import logo from '../public/favicon.svg'
import './site.css'

const REPO = 'https://github.com/Navneshwar/joase'
interface Release { tag_name: string; assets: { name: string; size: number; browser_download_url: string }[] }

/** The newest release, so that this page needs no change for a new version. Without an answer the buttons open the release page. */
function useRelease() {
  const [release, setRelease] = useState<Release | null>(null)
  useEffect(() => {
    fetch('https://api.github.com/repos/Navneshwar/joase/releases/latest').then(r => r.ok ? r.json() : null).then(setRelease).catch(() => {})
  }, [])
  return release
}

function Downloads({ release }: { release: Release | null }) {
  return (
    <div className="downloads">
      {[['Windows', '.exe'], ['Android', '.apk']].map(([system, ending]) => {
        const file = release?.assets.find(a => a.name.endsWith(ending))
        return (
          <a key={system} className="button" href={file?.browser_download_url ?? `${REPO}/releases/latest`}>
            Download for {system}
            <small>{file ? `Version ${release!.tag_name.replace(/^v/, '')}, ${Math.round(file.size / 1e6)} MB` : 'Newest version, from GitHub'}</small>
          </a>
        )
      })}
    </div>
  )
}

const INSIDE = [
  ['598 interview questions', '467 in Python and 131 in SQL. Blind 75, NeetCode 150, Grind 75, LeetCode 75, Top Interview 150 and Top SQL 50 are complete.'],
  ['81 method pages', 'Moving pictures show how each method works. A quiz then asks which one fits.'],
  ['Practice tests', 'One easy, one medium and one hard question, with a clock and no hints.'],
  ['136 theory questions', 'Data structures, databases, OOP, operating systems and networks, to read or as flashcards.'],
  ['Your own questions', 'Paste a problem from class or from a website, and practise it like the others.'],
  ['An optional AI helper', 'It runs on your device and explains, gives hints and chats. JOASE works without it too.'],
]

function Site() {
  const release = useRelease()
  return (
    <>
      <div className="peach">
        <header className="wide">
          <span className="logo"><img src={logo} alt="" width="40" height="40" />JOASE</span>
          <a href={REPO}>Source code on GitHub</a>
        </header>
        <section className="wide hero">
          <h1>The interview app that remembers your mistakes</h1>
          <p>Practise coding interviews in Python and SQL. JOASE is free, open source and works offline, with no account.</p>
          <Downloads release={release} />
        </section>
        <img className="wide shot" src={pc} width="1600" height="956" alt="The JOASE roadmap: a mountain with one camp for each topic, and a knight who guides you" />
      </div>
      <main>
        <section className="purple">
          <div className="wide split">
            <div>
              <h2>See where your code goes wrong</h2>
              <p>Replay your own code or query step by step, and watch every value change.</p>
              <p>JOASE also notes what kind of mistake you made. When you make it again, the knight tells you:</p>
              <blockquote>In Two Sum on 3 March your mistake was “off by one”. You have made it 3 times now.</blockquote>
              <p>Questions you struggled with come back for review after 1, 3, 7, 14 and 30 days.</p>
            </div>
            <img src={replay} width="1600" height="956" loading="lazy" alt="A replay in JOASE: the current line is marked, and the lists below show their values at that step" />
          </div>
        </section>
        <section className="mint">
          <div className="wide">
            <h2>What’s inside</h2>
            <dl>{INSIDE.map(([title, text]) => <div key={title}><dt>{title}</dt><dd>{text}</dd></div>)}</dl>
            <img className="phones" src={phone} width="1620" height="814" loading="lazy" alt="JOASE on a phone: the roadmap, a question, the code editor and a replay" />
          </div>
        </section>
        <section className="green" id="download">
          <div className="wide">
            <h2>Get JOASE</h2>
            <Downloads release={release} />
            <div className="steps">
              <div>
                <h3>On Windows</h3>
                <ol>
                  <li>Open the downloaded file. It needs no administrator rights.</li>
                  <li>Windows may warn you, because the installer is not signed. If you downloaded it here, choose “More info”, then “Run anyway”.</li>
                </ol>
              </div>
              <div>
                <h3>On Android 10 or newer</h3>
                <ol>
                  <li>Open the downloaded file on your phone.</li>
                  <li>Android asks before it installs an app from outside the Play Store. Allow it for your browser.</li>
                </ol>
              </div>
            </div>
            <p>On a PC, code you run in JOASE can reach the same files you can. Only run code you trust.</p>
          </div>
        </section>
      </main>
      <footer className="wide">
        <p>JOASE is open source under the <a href={`${REPO}/blob/main/LICENSE`}>MIT licence</a>. The 45 problems adapted from CSES have <a href={`${REPO}/blob/main/content/LICENSES.md`}>their own licence</a>.</p>
        <p>Found a problem or have an idea? <a href={`${REPO}/issues`}>Tell us on GitHub</a>.</p>
        <p>JOASE is not connected with LeetCode, DataLemur or CSES.</p>
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><Site /></StrictMode>)
