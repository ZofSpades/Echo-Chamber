import { useState, useEffect } from 'react'
import ErrorMessage from './ErrorMessage'
import './PersonalityEditor.css'

interface Personality {
  key: string
  name: string
  traits: string[]
  style: string
  background: string
  is_default: boolean
}

interface Props {
  personality?: Personality | null
  onClose: () => void
  onSave: () => void
}

function PersonalityEditor({ personality, onClose, onSave }: Props) {
  const [key, setKey] = useState('')
  const [name, setName] = useState('')
  const [traitsInput, setTraitsInput] = useState('')
  const [style, setStyle] = useState('')
  const [background, setBackground] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isSaving, setIsSaving] = useState(false)

  const isEditMode = !!personality

  useEffect(() => {
    if (personality) {
      setKey(personality.key)
      setName(personality.name)
      setTraitsInput(personality.traits.join(', '))
      setStyle(personality.style)
      setBackground(personality.background)
    }
  }, [personality])

  const validateKey = (value: string): boolean => {
    // Only lowercase letters and underscores
    return /^[a-z_]+$/.test(value)
  }

  const handleKeyChange = (value: string) => {
    setKey(value.toLowerCase().replace(/[^a-z_]/g, ''))
  }

  const handleSave = async () => {
    setError(null)

    // Validation
    if (!key && !isEditMode) {
      setError('Please enter a unique key for this personality')
      return
    }

    if (!name.trim()) {
      setError('Please enter a name for this personality')
      return
    }

    const traits = traitsInput
      .split(',')
      .map(t => t.trim())
      .filter(t => t.length > 0)

    if (traits.length === 0) {
      setError('Please add at least one personality trait')
      return
    }

    if (traits.length > 10) {
      setError('Maximum 10 traits allowed. Please remove some traits.')
      return
    }

    if (!style.trim()) {
      setError('Please describe the speaking style')
      return
    }

    if (!background.trim()) {
      setError('Please provide a background for this personality')
      return
    }

    setIsSaving(true)

    try {
      const payload = {
        name: name.trim(),
        traits: traits,
        style: style.trim(),
        background: background.trim()
      }

      let response
      if (isEditMode) {
        // Update existing
        response = await fetch(`/api/v1/personalities/${key}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        })
      } else {
        // Create new
        response = await fetch('/api/v1/personalities/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            key: key,
            ...payload
          })
        })
      }

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Unable to save personality. Please try again.')
      }

      onSave()
      onClose()
    } catch (err: any) {
      setError(err.message || 'Unable to save personality. Please try again.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="personality-editor-overlay">
      <div className="personality-editor-modal">
        <div className="personality-editor-header">
          <h2>{isEditMode ? '✏️ Edit Personality' : '➕ Create Personality'}</h2>
          <button className="close-button" onClick={onClose}>✕</button>
        </div>

        {error && (
          <ErrorMessage 
            message={error} 
            onDismiss={() => setError(null)} 
          />
        )}

        <div className="personality-editor-content">
          {!isEditMode && (
            <div className="form-group">
              <label htmlFor="key">
                Key <span className="required">*</span>
              </label>
              <input
                id="key"
                type="text"
                className="form-input"
                placeholder="e.g., my_custom_personality"
                value={key}
                onChange={(e) => handleKeyChange(e.target.value)}
                disabled={isEditMode}
              />
              <p className="form-hint">
                Lowercase letters and underscores only. This cannot be changed later.
              </p>
            </div>
          )}

          <div className="form-group">
            <label htmlFor="name">
              Name <span className="required">*</span>
            </label>
            <input
              id="name"
              type="text"
              className="form-input"
              placeholder="e.g., The Explorer"
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={100}
            />
            <p className="form-hint">
              Display name for the personality
            </p>
          </div>

          <div className="form-group">
            <label htmlFor="traits">
              Traits <span className="required">*</span>
            </label>
            <input
              id="traits"
              type="text"
              className="form-input"
              placeholder="e.g., curious, adventurous, optimistic"
              value={traitsInput}
              onChange={(e) => setTraitsInput(e.target.value)}
            />
            <p className="form-hint">
              Comma-separated list of traits (1-10 traits)
            </p>
          </div>

          <div className="form-group">
            <label htmlFor="style">
              Speaking Style <span className="required">*</span>
            </label>
            <textarea
              id="style"
              className="form-textarea"
              placeholder="e.g., Enthusiastic and descriptive. Uses vivid imagery and metaphors."
              value={style}
              onChange={(e) => setStyle(e.target.value)}
              rows={3}
              maxLength={500}
            />
            <p className="form-hint">
              How this personality speaks and communicates
            </p>
          </div>

          <div className="form-group">
            <label htmlFor="background">
              Background <span className="required">*</span>
            </label>
            <textarea
              id="background"
              className="form-textarea"
              placeholder="e.g., An experienced traveler who has visited over 50 countries and loves sharing stories and insights."
              value={background}
              onChange={(e) => setBackground(e.target.value)}
              rows={4}
              maxLength={1000}
            />
            <p className="form-hint">
              Background story and context for the personality
            </p>
          </div>
        </div>

        <div className="personality-editor-footer">
          <button className="cancel-button" onClick={onClose} disabled={isSaving}>
            Cancel
          </button>
          <button 
            className="save-button" 
            onClick={handleSave}
            disabled={isSaving || (!key && !isEditMode) || !name}
          >
            {isSaving ? '⏳ Saving...' : isEditMode ? '💾 Update' : '✨ Create'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default PersonalityEditor
