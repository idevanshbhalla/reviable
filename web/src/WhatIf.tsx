import { useState } from 'react'
import { saveChange, tryChange } from './api'
import type { Alert, Offers, Pack } from './api'
import Proof from './Proof'

type Props = { offers: Offers; pack: Pack; onSaved: () => void }

export default function WhatIf({ offers, pack, onSaved }: Props) {
  const [offer, setOffer] = useState(Object.keys(offers)[0])
  const [attribute, setAttribute] = useState(Object.keys(pack.attributes)[0])
  const [value, setValue] = useState('')
  const [result, setResult] = useState<Alert[] | null>(null)
  const [message, setMessage] = useState('')

  function change(update: () => void) {
    update()
    setResult(null)
    setMessage('')
  }

  async function test() {
    try {
      setMessage('')
      setResult(await tryChange(offer, { [attribute]: value }))
    } catch (error) {
      setMessage((error as Error).message)
    }
  }

  async function save() {
    try {
      await saveChange(offer, { [attribute]: value })
      setResult(null)
      setValue('')
      setMessage(`${offer} is updated.`)
      onSaved()
    } catch (error) {
      setMessage((error as Error).message)
    }
  }

  const current = offers[offer].facts[attribute] ?? 'not recorded'

  return (
    <section className="whatif">
      <h2>What if we change an offer?</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          test()
        }}
      >
        <label>
          Offer
          <select value={offer} onChange={(e) => change(() => setOffer(e.target.value))}>
            {Object.keys(offers).map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          Change
          <select value={attribute} onChange={(e) => change(() => setAttribute(e.target.value))}>
            {Object.entries(pack.attributes).map(([key, { label }]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label>
          New value (now: {current.toLocaleString('en-IN')})
          <input required value={value} onChange={(e) => change(() => setValue(e.target.value))} />
        </label>
        <button className="main">Try it</button>
      </form>

      <div aria-live="polite">
        {message && <p className="hint">{message}</p>}
        {result && (
          <>
            <h3>
              {result.length} {result.length === 1 ? 'customer' : 'customers'} would come back
            </h3>
            {result.map((alert) => (
              <div key={alert.customer}>
                <strong>{alert.customer}</strong>
                <Proof alert={alert} />
              </div>
            ))}
            <p className="hint">Nothing is saved yet.</p>
            <button onClick={save}>Save this change</button>
          </>
        )}
      </div>
    </section>
  )
}