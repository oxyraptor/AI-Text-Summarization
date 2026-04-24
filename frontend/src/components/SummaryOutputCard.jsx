import { useState } from 'react'
import CopyButton from './CopyButton'
import DownloadButton from './DownloadButton'
import './SummaryOutputCard.css'

export default function SummaryOutputCard({ result, originalText, mode }) {
  const [activeTab, setActiveTab] = useState('summary')

  if (!result) return null

  const { summary_text, key_sentences = [], keywords = [], bullet_points = [], warnings = [] } = result

  return (
    <div className="output-card card">
      {/* ── Header ─────────────────────────────────────────────── */}
      <div className="output-header">
        <div className="output-title-row">
          <h3>Summary Results</h3>
          <span className={`badge badge-purple`}>
            {result.summary_type_used}
          </span>
        </div>
        <div className="output-actions">
          <CopyButton text={summary_text} />
          <DownloadButton text={summary_text} filename="summary" />
        </div>
      </div>

      {/* ── Warnings ────────────────────────────────────────────── */}
      {warnings.length > 0 && (
        <div className="output-warnings">
          {warnings.map((w, i) => (
            <p key={i} className="output-warning-item">⚠ {w}</p>
          ))}
        </div>
      )}

      {/* ── Tabs ────────────────────────────────────────────────── */}
      <div className="output-tabs">
        {['summary', ...(key_sentences.length > 0 ? ['key sentences'] : []), ...(keywords.length > 0 ? ['keywords'] : []), 'compare'].map(tab => (
          <button
            key={tab}
            className={`output-tab ${activeTab === tab ? 'output-tab--active' : ''}`}
            onClick={() => setActiveTab(tab)}
            id={`tab-${tab.replace(' ', '-')}`}
            type="button"
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {/* ── Tab Content ─────────────────────────────────────────── */}
      <div className="output-content">
        {activeTab === 'summary' && (
          <div className="summary-text-block">
            <p className="summary-text">{summary_text}</p>
            {bullet_points.length > 0 && (
              <div className="bullet-block">
                <h4>Bullet Points</h4>
                <ul>
                  {bullet_points.map((b, i) => (
                    <li key={i}>{b.replace(/^[•\-]\s*/, '')}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {activeTab === 'key sentences' && (
          <div className="key-sentences-list">
            {key_sentences.map((s, i) => (
              <div key={i} className="key-sentence-item">
                <span className="ks-rank">{i + 1}</span>
                <p className="ks-text">{s}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'keywords' && (
          <div className="keywords-cloud">
            {keywords.map((kw, i) => (
              <span key={i} className="keyword-chip">{kw}</span>
            ))}
          </div>
        )}

        {activeTab === 'compare' && (
          <div className="compare-view">
            <div className="compare-col">
              <h4>Original <span className="compare-label">({result.word_count_before} words)</span></h4>
              <div className="compare-text-box">
                <p>{originalText}</p>
              </div>
            </div>
            <div className="compare-col">
              <h4>Summary <span className="compare-label">({result.word_count_after} words)</span></h4>
              <div className="compare-text-box compare-text-box--highlight">
                <p>{summary_text}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
