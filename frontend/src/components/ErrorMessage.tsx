import { memo } from 'react'
import './ErrorMessage.css'

interface Props {
  message: string
  onDismiss?: () => void
  type?: 'error' | 'warning' | 'info'
}

function ErrorMessage({ message, onDismiss, type = 'error' }: Props) {
  const icons = {
    error: '❌',
    warning: '⚠️',
    info: 'ℹ️'
  }

  return (
    <div className={`error-message ${type}`}>
      <div className="error-content">
        <span className="error-icon">{icons[type]}</span>
        <span className="error-text">{message}</span>
      </div>
      {onDismiss && (
        <button className="error-dismiss" onClick={onDismiss} aria-label="Dismiss">
          ✕
        </button>
      )}
    </div>
  )
}

export default memo(ErrorMessage)
