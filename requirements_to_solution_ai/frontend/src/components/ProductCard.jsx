export default function ProductCard({ product }) {
  return (
    <div className="product-card">
      <div className="product-card-header">
        <div>
          <div className="product-name">{product.product_name}</div>
          <div className="product-category">{product.category}</div>
        </div>
        <div className="confidence-pill">{Math.round(product.confidence_score * 100)}% match</div>
      </div>
      <div className="product-reason">{product.reasoning}</div>
      <div className="feature-tags">
        {product.matched_features.map((f, i) => (
          <span className="feature-tag" key={i}>{f}</span>
        ))}
      </div>
      {product.documentation_links.map((link, i) => (
        <a className="doc-link" href={link} target="_blank" rel="noreferrer" key={i}>
          📄 View documentation →
        </a>
      ))}
    </div>
  )
}
