import { useState } from 'react'
import StudySession from './components/StudySession'
import Dashboard from './components/Dashboard'
import './App.css'

type Tab = 'study' | 'dashboard'

export default function App() {
  const [tab, setTab] = useState<Tab>('study')

  return (
    <div className="app">
      <header className="app-header">
        <span className="app-title">Exam&nbsp;P&nbsp;Engine</span>
        <nav className="app-nav">
          <button
            className={tab === 'study' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setTab('study')}
          >
            Study
          </button>
          <button
            className={tab === 'dashboard' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => setTab('dashboard')}
          >
            Dashboard
          </button>
        </nav>
      </header>

      <main className="app-main">
        {tab === 'study' ? <StudySession /> : <Dashboard />}
      </main>
    </div>
  )
}
