export type Alert = {
  id: number | null
  customer: string
  offer: string
  before: string[]
  now: string[]
}

export type Facts = Record<string, string | number>
export type Offers = Record<string, { facts: Facts }>
export type Pack = { attributes: Record<string, { label: string }> }

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })

  if (!response.ok) {
    const problem = await response.json().catch(() => null)
    const reason = problem?.detail
    throw new Error(
      typeof reason === 'string' ? reason : 'Cannot reach Reviable. Is the API running?',
    )
  }

  return response.json()
}

const offerPath = (offer: string) => `/offers/${encodeURIComponent(offer)}`

export const getPack = () => request<Pack>('/pack')
export const getAlerts = () => request<Alert[]>('/alerts')
export const getOffers = () => request<Offers>('/offers')

export const handleAlert = (id: number, decision: string, doneBy: string) =>
  request(`/alerts/${id}/handle`, 'POST', { decision, done_by: doneBy })

export const tryChange = (offer: string, facts: Facts) =>
  request<Alert[]>(`${offerPath(offer)}/what-if`, 'POST', facts)

export const saveChange = (offer: string, facts: Facts) =>
  request<Alert[]>(offerPath(offer), 'PATCH', facts)