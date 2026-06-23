const BASE = import.meta.env.VITE_API_BASE || '/api/v1'

export async function sendChatMessage(message) {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export async function fetchAnalytics() {
  const res = await fetch(`${BASE}/analytics`)
  if (!res.ok) throw new Error('Failed to load analytics')
  return res.json()
}
