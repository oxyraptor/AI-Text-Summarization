import { useState } from 'react'
import './TextInputArea.css'

const MIN_WORDS = 30
const MAX_WORDS = 15000

function countWords(text) {
  return text.trim().split(/\s+/).filter(Boolean).length
}

export default function TextInputArea({ value, onChange }) {
  const wordCount = countWords(value)
  const charCount = value.length
  const isUnderMin = value.trim() && wordCount < MIN_WORDS
  const isOverMax  = wordCount > MAX_WORDS
  const status = isOverMax ? 'error' : isUnderMin ? 'warn' : wordCount > 0 ? 'ok' : 'idle'

  return (
    <div className="text-input-wrap">
      <div className="text-input-header">
        <label className="text-input-label" htmlFor="main-text-input">Input Text</label>
        <div className="text-input-counters">
          <span className={`word-count word-count--${status}`}>
            {wordCount.toLocaleString()} words
          </span>
          <span className="char-count">{charCount.toLocaleString()} chars</span>
        </div>
      </div>

      <textarea
        id="main-text-input"
        className={`text-input-area text-input-area--${status}`}
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder="Paste your text here… (minimum 30 words, maximum 15,000 words)"
        rows={12}
        spellCheck={false}
      />

      {isUnderMin && (
        <p className="text-input-hint text-input-hint--warn">
          ⚠ Please enter at least {MIN_WORDS} words ({MIN_WORDS - wordCount} more needed).
        </p>
      )}
      {isOverMax && (
        <p className="text-input-hint text-input-hint--error">
          ✗ Text exceeds {MAX_WORDS.toLocaleString()} words. Long documents will be chunked automatically.
        </p>
      )}
    </div>
  )
}
