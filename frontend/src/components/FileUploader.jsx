import { useRef, useState } from 'react'
import './FileUploader.css'

const ACCEPTED = '.pdf,.txt,.md'
const MAX_MB   = 10

export default function FileUploader({ onFileSelect, selectedFile }) {
  const inputRef  = useRef(null)
  const [dragOver, setDragOver] = useState(false)
  const [sizeError, setSizeError] = useState('')

  function handleFile(file) {
    if (!file) return
    setSizeError('')
    if (file.size > MAX_MB * 1024 * 1024) {
      setSizeError(`File is too large (${(file.size / (1024*1024)).toFixed(1)} MB). Max ${MAX_MB} MB.`)
      return
    }
    const ext = file.name.split('.').pop().toLowerCase()
    if (!['pdf', 'txt', 'md'].includes(ext)) {
      setSizeError('Unsupported file type. Please upload a .pdf, .txt, or .md file.')
      return
    }
    onFileSelect(file)
  }

  function onInputChange(e) { handleFile(e.target.files[0]) }

  function onDrop(e) {
    e.preventDefault()
    setDragOver(false)
    handleFile(e.dataTransfer.files[0])
  }

  function clearFile(e) {
    e.stopPropagation()
    onFileSelect(null)
    setSizeError('')
    if (inputRef.current) inputRef.current.value = ''
  }

  return (
    <div
      className={`file-uploader ${dragOver ? 'file-uploader--drag' : ''} ${selectedFile ? 'file-uploader--filled' : ''}`}
      onClick={() => !selectedFile && inputRef.current?.click()}
      onDragOver={e => { e.preventDefault(); setDragOver(true)  }}
      onDragLeave={() => setDragOver(false)}
      onDrop={onDrop}
      role="button"
      aria-label="Upload file"
      tabIndex={0}
      onKeyDown={e => e.key === 'Enter' && inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED}
        className="file-input-hidden"
        onChange={onInputChange}
        id="file-upload-input"
      />

      {selectedFile ? (
        <div className="file-info">
          <span className="file-icon">📄</span>
          <div className="file-meta">
            <span className="file-name">{selectedFile.name}</span>
            <span className="file-size">{(selectedFile.size / 1024).toFixed(1)} KB</span>
          </div>
          <button className="btn btn-ghost btn-sm file-clear" onClick={clearFile} aria-label="Remove file">✕</button>
        </div>
      ) : (
        <div className="file-prompt">
          <div className="file-upload-icon">⬆</div>
          <p className="file-prompt-text">
            <strong>Drag & drop</strong> or <strong>click</strong> to upload
          </p>
          <p className="file-prompt-sub">PDF, TXT, or Markdown · Max {MAX_MB} MB</p>
        </div>
      )}

      {sizeError && <p className="file-error">{sizeError}</p>}
    </div>
  )
}
