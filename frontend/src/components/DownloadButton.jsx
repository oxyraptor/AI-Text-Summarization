import { useState } from 'react'
import './ActionButtons.css'

export default function DownloadButton({ text, filename = 'summary' }) {
  const [fmt, setFmt] = useState('txt')

  function handleDownload() {
    const content = fmt === 'md'
      ? `# Summary\n\n${text}\n`
      : text

    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
    const url  = URL.createObjectURL(blob)
    const a    = document.createElement('a')
    a.href     = url
    a.download = `${filename}.${fmt}`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="download-wrap">
      <select
        className="download-format"
        value={fmt}
        onChange={e => setFmt(e.target.value)}
        aria-label="Download format"
        id="download-format-select"
      >
        <option value="txt">.txt</option>
        <option value="md">.md</option>
      </select>
      <button
        className="btn btn-ghost btn-sm action-btn"
        onClick={handleDownload}
        aria-label="Download summary"
        id="download-button"
        type="button"
      >
        ↓ Download
      </button>
    </div>
  )
}
