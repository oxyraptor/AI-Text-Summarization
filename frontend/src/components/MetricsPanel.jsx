import './MetricsPanel.css'

function MetricCard({ label, value, sub, accent }) {
  return (
    <div className={`metric-card ${accent ? `metric-card--${accent}` : ''}`}>
      <div className="metric-value">{value}</div>
      <div className="metric-label">{label}</div>
      {sub && <div className="metric-sub">{sub}</div>}
    </div>
  )
}

export default function MetricsPanel({ result }) {
  if (!result) return null

  const {
    word_count_before,
    word_count_after,
    compression_ratio,
    processing_time_seconds,
    rouge_scores,
  } = result

  const compressionPct = Math.round((1 - compression_ratio) * 100)

  return (
    <div className="metrics-panel card">
      <h3 className="metrics-title">Quality Metrics</h3>
      <div className="metrics-grid">
        <MetricCard
          label="Original"
          value={word_count_before.toLocaleString()}
          sub="words"
          accent="blue"
        />
        <MetricCard
          label="Summary"
          value={word_count_after.toLocaleString()}
          sub="words"
          accent="green"
        />
        <MetricCard
          label="Compressed by"
          value={`${compressionPct}%`}
          sub={`ratio ${compression_ratio.toFixed(3)}`}
          accent="purple"
        />
        <MetricCard
          label="Processing Time"
          value={`${processing_time_seconds.toFixed(2)}s`}
          sub="server-side"
          accent="yellow"
        />
      </div>

      {rouge_scores && (
        <div className="rouge-scores">
          <h4>ROUGE Scores</h4>
          <div className="rouge-grid">
            {Object.entries(rouge_scores).map(([key, val]) => (
              <div key={key} className="rouge-item">
                <span className="rouge-key">{key.toUpperCase()}</span>
                <div className="rouge-bar-wrap">
                  <div className="rouge-bar" style={{ width: `${Math.round(val * 100)}%` }} />
                </div>
                <span className="rouge-val">{(val * 100).toFixed(1)}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
