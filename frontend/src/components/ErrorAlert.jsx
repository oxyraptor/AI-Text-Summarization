import './ErrorAlert.css'

export default function ErrorAlert({ message, onDismiss }) {
  if (!message) return null
  return (
    <div className="error-alert" role="alert" aria-live="assertive">
      <span className="error-icon">✗</span>
      <span className="error-message">{message}</span>
      {onDismiss && (
        <button className="error-dismiss" onClick={onDismiss} aria-label="Dismiss error">✕</button>
      )}
    </div>
  )
}
