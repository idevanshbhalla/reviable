import type { Alert } from './api'

export default function Proof({ alert }: { alert: Alert }) {
  return (
    <dl className="proof">
      <dt>Was stuck</dt>
      {alert.before.map((reason) => (
        <dd key={reason}>{reason}</dd>
      ))}
      <dt className="fits">Fits now</dt>
      {alert.now.map((reason) => (
        <dd key={reason}>{reason}</dd>
      ))}
    </dl>
  )
}