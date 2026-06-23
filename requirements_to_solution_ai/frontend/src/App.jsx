import { useState } from 'react'
import Sidebar from './components/Sidebar.jsx'
import ChatWorkspace from './pages/ChatWorkspace.jsx'
import ComparisonDashboard from './pages/ComparisonDashboard.jsx'
import AnalyticsDashboard from './pages/AnalyticsDashboard.jsx'

export default function App() {
  const [page, setPage] = useState('chat')
  const [result, setResult] = useState(null)

  return (
    <div className="app-shell">
      <Sidebar page={page} setPage={setPage} />
      <div className="main">
        {page === 'chat' && <ChatWorkspace result={result} setResult={setResult} />}
        {page === 'compare' && <ComparisonDashboard result={result} />}
        {page === 'analytics' && <AnalyticsDashboard />}
      </div>
    </div>
  )
}
