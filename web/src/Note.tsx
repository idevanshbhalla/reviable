import { useState } from 'react'
import { readNote, saveFindings } from './api'
import type { Finding, NoteResult, Pack } from './api'

type Props = { pack: Pack; onSaved: () => void }

const KINDS = { need: 'Wants', fact: 'About them', blocker: 'Waiting on' }

export default function Note({ pack, onSaved }: Props) {
  const [customer, setCustomer] = useState('')
  const [text, setText] = useState('')
  const [result, setResult] = useState<NoteResult | null>(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function run(work: () => Promise<void>) {
    setBusy(true)
    setMessage('')
    try {
      await work()
    } catch (error) {
      setMessage((error as Error).message)
    }
    setBusy(false)
  }

  const read = () => run(async () => setResult(await readNote(text)))

  const save = (findings: Finding[]) =>
    run(async () => {
      const fits = await saveFindings(customer.trim(), findings)
      setResult(null)
      setText('')
      setMessage(
        fits.length > 0
          ? `Saved. ${customer} fits now: ${fits.join(', ')}.`
          : `Saved. Nothing fits ${customer} yet. Reviable will keep checking.`,
      )
      onSaved()
    })

  function update(index: number, value: string | null) {
    if (!result) return
    const findings = result.findings.flatMap((finding, i) => {
      if (i !== index) return [finding]
      return value === null ? [] : [{ ...finding, value }]
    })
    setResult({ ...result, findings })
  }

  function label({ kind, name }: Finding) {
    const word = kind === 'blocker' ? pack.blockers[name] : pack.attributes[name].label
    return `${KINDS[kind]}: ${word}`
  }

  return (
    <section className="panel">
      <h2>Add a note</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault()
          read()
        }}
      >
        <label>
          Customer
          <input required value={customer} onChange={(e) => setCustomer(e.target.value)} />
        </label>
        <label>
          What did they say?
          <textarea
            required
            rows={4}
            maxLength={5000}
            value={text}
            onChange={(e) => {
              setText(e.target.value)
              setResult(null)
            }}
          />
        </label>
        <button className="main" disabled={busy}>
          {busy ? 'Working…' : 'Read note'}
        </button>
      </form>

      <div aria-live="polite">
        {message && <p className="hint">{message}</p>}
        {result && (
          <>
            <h3>Is this right?</h3>
            {result.findings.length === 0 && <p className="hint">Nothing useful found.</p>}
            {result.findings.map((finding, index) => (
              <div className="finding" key={`${finding.kind}-${finding.name}-${finding.quote}`}>
                <label>
                  {label(finding)}
                  {finding.kind !== 'blocker' && (
                    <input value={finding.value} onChange={(e) => update(index, e.target.value)} />
                  )}
                </label>
                <p className="hint">“{finding.quote}”</p>
                <button onClick={() => update(index, null)}>Remove</button>
              </div>
            ))}
            {result.unclear.length > 0 && (
              <p className="hint">Not used, please check: {result.unclear.join('; ')}</p>
            )}
            {result.findings.length > 0 && (
              <button className="main" disabled={busy} onClick={() => save(result.findings)}>
                Save for {customer}
              </button>
            )}
          </>
        )}
      </div>
    </section>
  )
}