import '@fontsource-variable/gabarito'
import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import pc from '../../docs/pictures/pc.webp'
import phone from '../../docs/pictures/phone.webp'
import replay from '../../docs/pictures/replay.webp'
import licences from '../licenses.txt?url'
import logo from '../public/favicon.svg'
import './site.css'
import versions from './versions.json'

const REPO = 'https://github.com/Navneshwar/joase'
interface Latest { version: string; platforms: { 'windows-x86_64': { url: string } }; windows: { size: number }; android: { url: string; size: number } }

/** The newest version, from the same file as the update button. So this page asks nobody but itself. Without an answer the buttons open the release page. */
function useLatest() {
  const [latest, setLatest] = useState<Latest | null>(null)
  useEffect(() => { fetch('./latest.json').then(r => r.ok ? r.json() : null).then(setLatest).catch(() => {}) }, [])
  return latest
}

function Downloads({ latest }: { latest: Latest | null }) {
  const files = [['Windows', latest?.platforms['windows-x86_64'].url, latest?.windows.size], ['Android', latest?.android.url, latest?.android.size]] as const
  return (
    <div className="downloads">
      {files.map(([system, url, size]) => (
        <a key={system} className="button" href={url ?? `${REPO}/releases/latest`}>
          Download for {system}
          <small>{size ? `Version ${latest!.version}, ${Math.round(size / 1e6)} MB` : 'Newest version, from GitHub'}</small>
        </a>
      ))}
    </div>
  )
}

const INSIDE = [
  ['1,033 interview questions', '885 in Python and 148 in SQL. Blind 75, NeetCode 150, Grind 75, LeetCode 75, Top Interview 150 and Top SQL 50 are complete.'],
  ['81 method pages', 'Each one shows its method step by step in moving pictures, from two pointers to window functions. There is also a quiz where you read a question and pick the method that fits.'],
  ['Practice tests', 'One easy, one medium and one hard question against the clock. Hints are off.'],
  ['Duels with friends', 'After a test you get a short code. A friend types it in, gets the same questions, and JOASE says who won. No accounts, no internet.'],
  ['136 theory questions', 'Databases, operating systems, networks, OOP and more, to read or as flashcards.'],
  ['Your own questions', 'Paste a problem from class or from a website and practise it like the others.'],
  ['An optional AI helper', 'It explains code and gives hints on your own device. On Android it is a 1.1 GB download inside the app. On a PC it needs Ollama, a free program that runs AI models. You can skip it and use the written hints.'],
]

function Site() {
  const latest = useLatest()
  return (
    <>
      <div className="peach">
        <header className="wide">
          <span className="logo"><img src={logo} alt="" width="40" height="40" />JOASE</span>
          <a href={REPO}>Source code on GitHub</a>
        </header>
        <section className="wide hero">
          <h1>The interview app that remembers your mistakes</h1>
          <p>Practise coding interviews in Python and SQL on your PC or phone. JOASE is free and open source. It works offline and needs no account.</p>
          <Downloads latest={latest} />
          <p><a href="./app/">Or try it in your browser</a>, with nothing to install. The first start loads 26 MB.</p>
          <p className="maker">JOASE is an individual project by <a href="https://github.com/Navneshwar">Navneshwar</a>.</p>
        </section>
        <img className="wide shot" src={pc} width="1600" height="956" alt="The JOASE roadmap: a mountain with one camp for each topic, and a knight who guides you" />
      </div>
      <main>
        <section className="purple">
          <div className="wide split">
            <div>
              <h2>See where your code goes wrong</h2>
              <p>Replay your own code or query step by step, and watch every value change.</p>
              <p>JOASE also notes what kind of mistake you made. If you make it again in another question, the knight reminds you. For example:</p>
              <blockquote>In Two Sum on 3 March your mistake was “off by one”. You have made it 3 times now.</blockquote>
              <p>Questions you struggled with come back the next day. Each time you pass, the wait grows, up to 30 days.</p>
            </div>
            <img src={replay} width="1600" height="956" loading="lazy" alt="A replay in JOASE: the current line is marked, and the lists below show their values at that step" />
          </div>
        </section>
        <section className="mint">
          <div className="wide">
            <h2>Questions, lessons and tests</h2>
            <dl>{INSIDE.map(([title, text]) => <div key={title}><dt>{title}</dt><dd>{text}</dd></div>)}</dl>
            <img className="phones" src={phone} width="1620" height="814" loading="lazy" alt="JOASE on a phone: the roadmap, a question, the code editor and a replay" />
          </div>
        </section>
        <section className="news" id="new">
          <div className="wide">
            <h2>What is new</h2>
            {versions.map(({ version, date, changes }, i) => (
              <details key={version} open={i === 0}>
                <summary><h3>JOASE {version}</h3><span>{date}</span></summary>
                <ul>{changes.map(text => <li key={text}>{text}</li>)}</ul>
              </details>
            ))}
            <p>To get the newest version, press “Update JOASE” in Settings. If you have 0.6.2 or older, install it once from below.</p>
          </div>
        </section>
        <section className="green" id="download">
          <div className="wide">
            <h2>Get JOASE</h2>
            <Downloads latest={latest} />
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
            <h3>In your browser</h3>
            <p><a href="./app/">Open JOASE</a>. It has everything except the AI helper. Your progress stays in this browser, and clearing the browser’s data deletes it. So save a copy now and then, under Settings.</p>
            <p>On a PC, code you run in JOASE can reach the same files you can. Only run code you trust.</p>
          </div>
        </section>
      </main>
      <footer className="wide">
        <p>JOASE is open source under the <a href={`${REPO}/blob/main/LICENSE`}>MIT licence</a>. The 68 problems adapted from the CSES Problem Set by Antti Laaksonen and others are under <a href={`${REPO}/blob/main/content/LICENSES.md`}>CC BY-NC-SA 4.0</a>. JOASE also uses <a href={licences}>software by other people</a>.</p>
        <p>Found a problem or have an idea? <a href={`${REPO}/issues`}>Tell me on GitHub</a>.</p>
        <p>JOASE is not connected with LeetCode, NeetCode, DataLemur, GeeksforGeeks, HackerRank or CSES. All names belong to their owners and only say which known question an exercise is related to. <a href={`${REPO}/blob/main/NOTICE.md`}>Sources and removal requests</a>.</p>
        <p id="privacy">JOASE collects no personal data. This page sets no cookies and has no tracking. Like every host, GitHub sees the IP address of its visitors. <a href={`${REPO}/blob/main/PRIVACY.md`}>All about privacy</a>.</p>
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><Site /></StrictMode>)
