export default function Sidebar({ page, setPage }) {
  const items = [
    { id: 'chat', label: 'Chat Workspace', icon: '💬' },
    { id: 'compare', label: 'Comparison', icon: '📊' },
    { id: 'analytics', label: 'Analytics', icon: '📈' },
  ]
  return (
    <div className="sidebar">
      <div className="brand">
        <span className="brand-dot" />
        Requirements-to-Solution AI
      </div>
      {items.map(item => (
        <div
          key={item.id}
          className={`nav-item ${page === item.id ? 'active' : ''}`}
          onClick={() => setPage(item.id)}
        >
          <span>{item.icon}</span>
          <span>{item.label}</span>
        </div>
      ))}
    </div>
  )
}
