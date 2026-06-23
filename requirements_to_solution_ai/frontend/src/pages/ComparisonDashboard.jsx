export default function ComparisonDashboard({ result }) {
  if (!result || !result.comparison_table) {
    return (
      <div>
        <div className="page-title">Product Comparison</div>
        <div className="page-subtitle">Run a query in the Chat Workspace to populate a comparison table.</div>
        <div className="glass" style={{ padding: 24 }}>
          <div className="empty-state">No comparison data yet.</div>
        </div>
      </div>
    )
  }

  const { features, products } = result.comparison_table
  const productNames = Object.keys(products)

  return (
    <div>
      <div className="page-title">Product Comparison</div>
      <div className="page-subtitle">Feature-by-feature comparison for: "{result.customer_requirement}"</div>
      <div className="glass" style={{ padding: 20, overflowX: 'auto' }}>
        <table className="compare">
          <thead>
            <tr>
              <th>Feature</th>
              {productNames.map(name => <th key={name}>{name}</th>)}
            </tr>
          </thead>
          <tbody>
            {features.map(f => (
              <tr key={f}>
                <td>{f}</td>
                {productNames.map(name => <td key={name}>{products[name][f]}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
