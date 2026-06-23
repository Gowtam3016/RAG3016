import { useEffect, useState } from 'react'
import { fetchAnalytics } from '../api/client.js'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'

export default function AnalyticsDashboard() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetchAnalytics().then(setData).catch(() => {})
  }, [])

  if (!data) {
    return (
      <div>
        <div className="page-title">Analytics Dashboard</div>
        <div className="skeleton" style={{ height: 200 }} />
      </div>
    )
  }

  return (
    <div>
      <div className="page-title">Analytics Dashboard</div>
      <div className="page-subtitle">Live usage metrics for the recommendation engine.</div>

      <div className="metric-grid">
        <div className="glass metric-card">
          <div className="metric-value">{data.queries_processed}</div>
          <div className="metric-label">Queries Processed</div>
        </div>
        <div className="glass metric-card">
          <div className="metric-value">{data.average_retrieval_score}</div>
          <div className="metric-label">Avg Retrieval Score</div>
        </div>
        <div className="glass metric-card">
          <div className="metric-value">{data.average_latency_ms} ms</div>
          <div className="metric-label">Avg Response Latency</div>
        </div>
        <div className="glass metric-card">
          <div className="metric-value">{data.top_domains.length}</div>
          <div className="metric-label">Domains Covered</div>
        </div>
      </div>

      <div className="glass" style={{ padding: 20, height: 320, marginBottom: 20 }}>
        <h3 style={{ marginTop: 0, color: 'var(--text-dim)', fontSize: 13, textTransform: 'uppercase' }}>
          Most Recommended Products
        </h3>
        <ResponsiveContainer width="100%" height="85%">
          <BarChart data={data.most_recommended_products}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e273a" />
            <XAxis dataKey="name" stroke="#9AA3B2" fontSize={11} />
            <YAxis stroke="#9AA3B2" fontSize={11} allowDecimals={false} />
            <Tooltip contentStyle={{ background: '#161D2C', border: '1px solid rgba(245,179,1,0.2)' }} />
            <Bar dataKey="count" fill="#F5B301" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {data.queries_processed === 0 && (
        <div className="empty-state">Run a few queries in the Chat Workspace to see analytics populate here.</div>
      )}
    </div>
  )
}
