import { useState, useCallback } from 'react'
import TextInputArea from '../components/TextInputArea'
import FileUploader from '../components/FileUploader'
import ModeSelector from '../components/ModeSelector'
import SummaryOptions from '../components/SummaryOptions'
import SummaryOutputCard from '../components/SummaryOutputCard'
import MetricsPanel from '../components/MetricsPanel'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'
import { summarizeText, summarizeFile, getExamples } from '../services/api'
import './HomePage.css'

const MIN_WORDS = 30

function wordCount(text) {
  return text.trim().split(/\s+/).filter(Boolean).length
}

export default function HomePage() {
  // ── Input state ──────────────────────────────────────────────
  const [inputMode, setInputMode] = useState('text')  // 'text' | 'file'
  const [text, setText]           = useState('')
  const [file, setFile]           = useState(null)

  // ── Options ───────────────────────────────────────────────────
  const [mode, setMode]                   = useState('hybrid')
  const [length, setLength]               = useState('medium')
  const [extractKeywords, setExtractKw]   = useState(true)

  // ── Status ────────────────────────────────────────────────────
  const [loading, setLoading]   = useState(false)
  const [error, setError]       = useState('')
  const [result, setResult]     = useState(null)

  // ── Derived ───────────────────────────────────────────────────
  const wc = wordCount(text)
  const textValid   = inputMode === 'text' ? wc >= MIN_WORDS : true
  const fileValid   = inputMode === 'file' ? !!file : true
  const canSubmit   = !loading && (inputMode === 'text' ? textValid : fileValid)

  // ── Handlers ─────────────────────────────────────────────────

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setResult(null)
    setLoading(true)

    try {
      const options = { mode, length, extract_keywords: extractKeywords }
      let data

      if (inputMode === 'text') {
        data = await summarizeText({ text, ...options })
      } else {
        data = await summarizeFile(file, options)
      }

      setResult(data)
      // Smooth scroll to results
      setTimeout(() => document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth' }), 100)
    } catch (err) {
      const msg = err?.response?.data?.detail
        || err?.message
        || 'An unexpected error occurred. Please try again.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  async function loadExample() {
    try {
      const examples = await getExamples()
      if (examples?.length) {
        const ex = examples[Math.floor(Math.random() * examples.length)]
        setText(ex.text)
        setInputMode('text')
        setMode(ex.suggested_mode || 'hybrid')
      }
    } catch {
      setError('Could not load examples. Is the backend running?')
    }
  }

  function handleReset() {
    setText('')
    setFile(null)
    setResult(null)
    setError('')
  }

  return (
    <div className="home-page">
      {loading && <LoadingSpinner message={`Running ${mode} summarisation…`} />}

      {/* ── Hero Header ─────────────────────────────────────────── */}
      <header className="hero">
        <div className="container hero-inner">
          <div className="hero-badge">
            <span className="badge badge-purple">NLP Learning Project</span>
          </div>
          <h1 className="hero-title">
            AI Text <span className="gradient-text">Summarizer</span>
          </h1>
          <p className="hero-subtitle">
            Extractive &amp; Abstractive NLP summarisation — TF-IDF + TextRank meets transformer models.
            <br />Paste text or upload a PDF and generate intelligent summaries instantly.
          </p>
          <div className="hero-pills">
            <span className="pill">🔍 TF-IDF Ranking</span>
            <span className="pill">🕸 TextRank PageRank</span>
            <span className="pill">✨ DistilBART Transformer</span>
            <span className="pill">📄 PDF Support</span>
          </div>
        </div>
      </header>

      <main className="container main-layout">
        {/* ── Input Panel ─────────────────────────────────────── */}
        <section className="input-section card" aria-label="Input">
          {/* Input mode tabs */}
          <div className="input-mode-tabs">
            <button
              className={`input-mode-tab ${inputMode === 'text' ? 'input-mode-tab--active' : ''}`}
              onClick={() => setInputMode('text')}
              id="tab-text-input"
              type="button"
            >
              📝 Paste Text
            </button>
            <button
              className={`input-mode-tab ${inputMode === 'file' ? 'input-mode-tab--active' : ''}`}
              onClick={() => setInputMode('file')}
              id="tab-file-upload"
              type="button"
            >
              📁 Upload File
            </button>
          </div>

          <form onSubmit={handleSubmit} noValidate>
            {inputMode === 'text' ? (
              <TextInputArea value={text} onChange={setText} />
            ) : (
              <FileUploader onFileSelect={setFile} selectedFile={file} />
            )}

            <div className="form-divider" />
            <ModeSelector value={mode} onChange={setMode} />

            <div className="form-divider" />
            <SummaryOptions
              length={length}
              onLengthChange={setLength}
              extractKeywords={extractKeywords}
              onKeywordsChange={setExtractKw}
            />

            <ErrorAlert message={error} onDismiss={() => setError('')} />

            <div className="form-actions">
              <button
                type="button"
                className="btn btn-ghost"
                onClick={loadExample}
                id="load-example-btn"
              >
                🎲 Load Example
              </button>
              <div className="form-actions-right">
                {(result || text || file) && (
                  <button
                    type="button"
                    className="btn btn-ghost"
                    onClick={handleReset}
                    id="reset-btn"
                  >
                    ↺ Reset
                  </button>
                )}
                <button
                  type="submit"
                  className="btn btn-primary btn-lg"
                  disabled={!canSubmit}
                  id="summarize-btn"
                >
                  {loading ? '⏳ Summarising…' : '✦ Summarise'}
                </button>
              </div>
            </div>
          </form>
        </section>

        {/* ── Results ─────────────────────────────────────────── */}
        {result && (
          <section id="results-section" aria-label="Results">
            <MetricsPanel result={result} />
            <SummaryOutputCard
              result={result}
              originalText={inputMode === 'text' ? text : `[File: ${file?.name}]`}
              mode={mode}
            />
          </section>
        )}
      </main>

      {/* ── Footer ──────────────────────────────────────────────── */}
      <footer className="footer">
        <div className="container footer-inner">
          <p>AI Text Summarizer · FastAPI + React · DistilBART + TF-IDF + TextRank</p>
          <p className="footer-sub">Built as an NLP learning project — extractive and abstractive approaches</p>
        </div>
      </footer>
    </div>
  )
}
