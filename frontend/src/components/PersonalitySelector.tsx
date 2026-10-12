import { Personality } from '../types'
import './PersonalitySelector.css'

interface Props {
  personalities: Personality[]
  selected: string
  onSelect: (key: string) => void
}

const personalityIcons: Record<string, string> = {
  assistant: '🤖',
  future_you: '🔮',
  motivational_coach: '💪',
  philosopher: '🧠',
  comedian: '😂'
}

function PersonalitySelector({ personalities, selected, onSelect }: Props) {
  if (personalities.length === 0) {
    return <div className="loading">Loading personalities...</div>
  }

  return (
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
        </div>
      ))}
    </div>
  )
}

export default PersonalitySelector
