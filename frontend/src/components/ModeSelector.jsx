import './ModeSelector.css'

const MODES = [
  {
    id: 'extractive',
    label: 'Extractive',
    icon: '🔍',
    desc: 'Selects the most important original sentences using TF-IDF + TextRank. Fast and deterministic.',
  },
  {
    id: 'abstractive',
    label: 'Abstractive',
    icon: '✨',
    desc: 'Generates a rewritten, concise summary using a transformer model (DistilBART).',
  },
  {
    id: 'hybrid',
    label: 'Hybrid',
    icon: '⚡',
    desc: 'Combines both: extractive pre-pass on long docs, then abstractive generation.',
  },
]

export default function ModeSelector({ value, onChange }) {
  return (
    <div className="mode-selector">
      <h4 className="mode-selector-title">Summarisation Mode</h4>
      <div className="mode-cards">
        {MODES.map(mode => (
          <button
            key={mode.id}
            className={`mode-card ${value === mode.id ? 'mode-card--active' : ''}`}
            onClick={() => onChange(mode.id)}
            id={`mode-${mode.id}`}
            type="button"
          >
            <span className="mode-icon">{mode.icon}</span>
            <span className="mode-label">{mode.label}</span>
            <span className="mode-desc">{mode.desc}</span>
          </button>
        ))}
      </div>
    </div>
  )
}
