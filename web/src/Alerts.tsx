import type { Alert } from './api'
import Proof from './Proof'

type Props = {
  alerts: Alert[]
  canDecide: boolean
  onDecide: (alert: Alert, decision: string) => void
}

export default function Alerts({ alerts, canDecide, onDecide }: Props) {
  return (
    <section>
      <h2>Ready to move forward ({alerts.length})</h2>
      {!canDecide && <p className="hint">Enter your name at the top to approve or dismiss.</p>}
      {alerts.length === 0 && (
        <p className="hint">Nothing waiting. When an offer changes, customers who fit will appear here.</p>
      )}

      {alerts.map((alert) => (
        <article key={alert.id}>
          <h3>{alert.customer}</h3>
          <p className="offer">{alert.offer}</p>
          <Proof alert={alert} />
          <div className="buttons">
            <button className="main" disabled={!canDecide} onClick={() => onDecide(alert, 'approved')}>
              Approve
            </button>
            <button disabled={!canDecide} onClick={() => onDecide(alert, 'dismissed')}>
              Dismiss
            </button>
          </div>
        </article>
      ))}
    </section>
  )
}