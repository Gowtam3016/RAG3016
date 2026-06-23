import ProductCard from './ProductCard.jsx'

export default function EvidencePanel({ result, loading }) {
  if (loading) {
    return (
      <div className="glass evidence-panel">
        <h3>Recommended Products</h3>
        <div className="skeleton" style={{ height: 90, marginBottom: 12 }} />
        <div className="skeleton" style={{ height: 90, marginBottom: 12 }} />
        <h3>Evidence</h3>
        <div className="skeleton" style={{ height: 50, marginBottom: 8 }} />
        <div className="skeleton" style={{ height: 50 }} />
      </div>
    )
  }

  if (!result) {
    return (
      <div className="glass evidence-panel">
        <div className="empty-state">
          Ask about a requirement to see recommended products,<br />
          matched features, and supporting documentation here.
        </div>
      </div>
    )
  }

  return (
    <div className="glass evidence-panel">
      <h3>Recommended Product</h3>
      {result.recommended_products.length === 0 && (
        <div className="empty-state">No confident match in the current snapshot.</div>
      )}
      {result.recommended_products.map((p, i) => <ProductCard product={p} key={i} />)}

      {result.alternative_products.length > 0 && (
        <>
          <h3>Alternatives</h3>
          {result.alternative_products.map((p, i) => <ProductCard product={p} key={i} />)}
        </>
      )}

      {result.references.length > 0 && (
        <>
          <h3>Knowledge Base Evidence</h3>
          {result.references.map((r, i) => (
            <div className="evidence-chunk" key={i}>
              <div className="src">{r.metadata.source} · {r.metadata.product_name} · score {r.score}</div>
              {r.text}
            </div>
          ))}
        </>
      )}
    </div>
  )
}
