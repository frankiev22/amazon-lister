export default function Summary({ results, onStartOver }) {
  if (!results) return null

  return (
    <div className="summary-section">
      <div className="summary-card">
        <div className="summary-icon">&#10003;</div>
        <h2>Listings Added</h2>
        <div className="summary-stats">
          <div className="summary-stat">
            <span className="big-num">{results.added}</span>
            <span>Successfully Added</span>
          </div>
          {results.failed > 0 && (
            <div className="summary-stat error">
              <span className="big-num">{results.failed}</span>
              <span>Failed</span>
            </div>
          )}
        </div>

        {results.results && (
          <div className="summary-details">
            {results.results.map((r, i) => (
              <div key={i} className={`summary-item ${r.status}`}>
                <span className="summary-status">
                  {r.status === 'success' ? '\u2713' : '\u2717'}
                </span>
                <span className="summary-message">{r.message}</span>
                <span className="summary-sku mono">{r.sku}</span>
              </div>
            ))}
          </div>
        )}

        <div className="summary-actions">
          <button className="btn primary" onClick={onStartOver}>
            Start Over
          </button>
        </div>
      </div>
    </div>
  )
}
