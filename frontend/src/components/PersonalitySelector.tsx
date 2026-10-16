import { useState } from 'react'
import { Personality } from '../types'
import PersonalityEditor from './PersonalityEditor'
import './PersonalitySelector.css'

interface Props {
  personalities: Personality[]
  selected: string
  onSelect: (key: string) => void
  onUpdate: () => void
}

const personalityIcons: Record<string, string> = {
  assistant: '🤖',
  future_you: '🔮',
  motivational_coach: '💪',
  philosopher: '🧠',
  comedian: '😂'
}

function PersonalitySelector({ personalities, selected, onSelect, onUpdate }: Props) {
  const [showEditor, setShowEditor] = useState(false)
  const [editingPersonality, setEditingPersonality] = useState<Personality | null>(null)
  const [deletingKey, setDeletingKey] = useState<string | null>(null)

  if (personalities.length === 0) {
    return <div className="loading">Loading personalities...</div>
  }

  const handleCreate = () => {
    setEditingPersonality(null)
    setShowEditor(true)
  }

  const handleEdit = (personality: Personality, e: React.MouseEvent) => {
    e.stopPropagation()
    setEditingPersonality(personality)
    setShowEditor(true)
  }

  const handleDelete = async (key: string, e: React.MouseEvent) => {
    e.stopPropagation()
    
    if (!confirm(`Are you sure you want to delete this personality?`)) {
      return
    }

    setDeletingKey(key)

    try {
      const response = await fetch(`/api/v1/personalities/${key}`, {
        method: 'DELETE'
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to delete personality')
      }

      onUpdate()
    } catch (err) {
      console.error('Failed to delete personality:', err)
      alert('Failed to delete personality')
    } finally {
      setDeletingKey(null)
    }
  }

  const handleSave = () => {
    onUpdate()
  }

  return (
    <>
      <div className="personality-selector">
        {personalities.map((personality) => (
          <div
            key={personality.key}
            className={`personality-card ${selected === personality.key ? 'selected' : ''}`}
            onClick={() => onSelect(personality.key)}
          >
            <div className="personality-icon">
              {personalityIcons[personality.key] || '🎭'}
            </div>
            <div className="personality-info">
              <h3>{personality.name}</h3>
              <p className="personality-style">{personality.style}</p>
              <div className="personality-traits">
                {personality.traits.slice(0, 3).map((trait, i) => (
                  <span key={i} className="trait-badge">{trait}</span>
                ))}
              </div>
            </div>
            {!personality.is_default && (
              <div className="personality-actions">
                <button
                  className="action-btn edit"
                  onClick={(e) => handleEdit(personality, e)}
                  title="Edit personality"
                >
                  ✏️
                </button>
                <button
                  className="action-btn delete"
                  onClick={(e) => handleDelete(personality.key, e)}
                  disabled={deletingKey === personality.key}
                  title="Delete personality"
                >
                  {deletingKey === personality.key ? '⏳' : '🗑️'}
                </button>
              </div>
            )}
          </div>
        ))}

        <div className="personality-card create-card" onClick={handleCreate}>
          <div className="personality-icon">➕</div>
          <div className="personality-info">
            <h3>Create Custom</h3>
            <p className="personality-style">Design your own AI personality</p>
          </div>
        </div>
      </div>

      {showEditor && (
        <PersonalityEditor
          personality={editingPersonality}
          onClose={() => setShowEditor(false)}
          onSave={handleSave}
        />
      )}
    </>
  )
}

export default PersonalitySelector
