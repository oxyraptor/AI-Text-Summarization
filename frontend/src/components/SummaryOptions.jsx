import './SummaryOptions.css'

const LENGTH_OPTIONS = [
  { value: 'short',  label: 'Short',  hint: '3–5 sentences' },
  { value: 'medium', label: 'Medium', hint: '6–8 sentences' },
  { value: 'long',   label: 'Long',   hint: '10+ sentences' },
]

export default function SummaryOptions({ length, onLengthChange, extractKeywords, onKeywordsChange }) {
  return (
    <div className="summary-options">
      <div className="options-row">
        <div className="option-group">
          <span className="option-label">Summary Length</span>
          <div className="length-tabs" role="group" aria-label="Summary length">
            {LENGTH_OPTIONS.map(opt => (
              <button
                key={opt.value}
                id={`length-${opt.value}`}
                type="button"
                className={`length-tab ${length === opt.value ? 'length-tab--active' : ''}`}
                onClick={() => onLengthChange(opt.value)}
                title={opt.hint}
              >
                {opt.label}
                <span className="length-hint">{opt.hint}</span>
              </button>
            ))}
          </div>
        </div>

        <label className="toggle-wrap" htmlFor="keywords-toggle">
          <span className="option-label">Extract Keywords</span>
          <div className={`toggle ${extractKeywords ? 'toggle--on' : ''}`}>
            <input
              id="keywords-toggle"
              type="checkbox"
              className="toggle-input"
              checked={extractKeywords}
              onChange={e => onKeywordsChange(e.target.checked)}
            />
            <div className="toggle-thumb" />
          </div>
        </label>
      </div>
    </div>
  )
}
