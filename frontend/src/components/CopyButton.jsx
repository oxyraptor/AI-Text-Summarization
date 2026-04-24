import { useState } from 'react'
import './ActionButtons.css'

export default function CopyButton({ text }) {
  const [copied, setCopied] = useState(false)

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      // Fallback for older browsers
      const ta = document.createElement('textarea')
      ta.value = text
      document.body.appendChild(ta)
      ta.select()
      document.execCommand('copy')
      document.body.removeChild(ta)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  return (
    <button
      className={`btn btn-ghost btn-sm action-btn ${copied ? 'action-btn--success' : ''}`}
      onClick={handleCopy}
      aria-label="Copy summary to clipboard"
      id="copy-button"
      type="button"
    >
      {copied ? '✓ Copied!' : '⎘ Copy'}
    </button>
  )
}
