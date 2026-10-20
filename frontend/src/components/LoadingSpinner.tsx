import { memo } from 'react'
import './LoadingSpinner.css'

interface Props {
  size?: 'small' | 'medium' | 'large'
  text?: string
  fullscreen?: boolean
}

function LoadingSpinner({ size = 'medium', text, fullscreen = false }: Props) {
  if (fullscreen) {
    return (
      <div className="loading-spinner-fullscreen">
        <div className={`spinner ${size}`}>
          <div className="spinner-circle"></div>
        </div>
        {text && <p className="loading-text">{text}</p>}
      </div>
    )
  }

  return (
    <div className="loading-spinner-inline">
      <div className={`spinner ${size}`}>
        <div className="spinner-circle"></div>
      </div>
      {text && <p className="loading-text">{text}</p>}
    </div>
  )
}

export default memo(LoadingSpinner)
