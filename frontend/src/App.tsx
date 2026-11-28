import { useState } from 'react'
import CreateCampaign from './components/CreateCampaign'
import Editor from './components/Editor'

type Tab = 'create' | 'editor'

export default function App() {
  const [tab, setTab] = useState<Tab>('editor')
  const [openId, setOpenId] = useState<number | null>(null)

  const handleCreated = (keitaroId: number) => {
    setOpenId(keitaroId)
    setTab('editor')
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Keitaro wrapper</h1>
        <nav className="tabs">
          <button
            className={tab === 'editor' ? 'tab active' : 'tab'}
            onClick={() => setTab('editor')}
          >
            Редактор
          </button>
          <button
            className={tab === 'create' ? 'tab active' : 'tab'}
            onClick={() => setTab('create')}
          >
            Создать кампанию
          </button>
        </nav>
      </header>

      <main>
        {tab === 'create' ? (
          <CreateCampaign onCreated={handleCreated} />
        ) : (
          <Editor initialId={openId} />
        )}
      </main>
    </div>
  )
}