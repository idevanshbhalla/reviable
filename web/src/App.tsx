import { useEffect, useState } from 'react'
import Alerts from './Alerts'
import { getAlerts, getOffers, getPack, handleAlert } from './api'
import type { Alert, Offers, Pack } from './api'
import Note from './Note'
import WhatIf from './WhatIf'

type Data = { alerts: Alert[]; offers: Offers; pack: Pack }

async function loadAll(): Promise<Data> {
  const [alerts, offers, pack] = await Promise.all([getAlerts(), getOffers(), getPack()])
  return { alerts, offers, pack }
}

export default function App() {
  const [data, setData] = useState<Data | null>(null)
  const [name, setName] = useState(localStorage.getItem('name') ?? '')
  const [error, setError] = useState('')

  useEffect(() => {
    loadAll().then(setData, (problem: Error) => setError(problem.message))
  }, [])

  async function refresh() {
    try {
      setData(await loadAll())
      setError('')
    } catch (problem) {
      setError((problem as Error).message)
    }
  }

  async function decide(alert: Alert, decision: string) {
    try {
      await handleAlert(alert.id!, decision, name.trim())
      await refresh()
    } catch (problem) {
      await refresh()
      setError((problem as Error).message)
    }
  }

  function rememberName(newName: string) {
    setName(newName)
    localStorage.setItem('name', newName)
  }

  return (
    <>
      <header>
        <h1>Reviable</h1>
        <label>
          Your name
          <input value={name} onChange={(event) => rememberName(event.target.value)} />
        </label>
      </header>

      {error && (
        <p className="error" role="alert">
          {error} <button onClick={refresh}>Refresh</button>
        </p>
      )}

      {!data && !error && <p className="hint loading">Loading…</p>}

      {data && (
        <main>
          <Alerts alerts={data.alerts} canDecide={name.trim() !== ''} onDecide={decide} />
          <div className="side">
            <Note pack={data.pack} onSaved={refresh} />
            {Object.keys(data.offers).length > 0 && (
              <WhatIf offers={data.offers} pack={data.pack} onSaved={refresh} />
            )}
          </div>
        </main>
      )}
    </>
  )
}