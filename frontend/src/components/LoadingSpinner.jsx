import './LoadingSpinner.css'

export default function LoadingSpinner({ message = 'Processing your text…' }) {
  return (
    <div className="spinner-overlay" role="status" aria-live="polite">
      <div className="spinner-card">
        <div className="spinner-rings">
          <div className="ring ring--1" />
          <div className="ring ring--2" />
          <div className="ring ring--3" />
        </div>
        <p className="spinner-message">{message}</p>
        <p className="spinner-sub">This may take 15–30 seconds for long documents</p>
      </div>
    </div>
  )
}
