import { useState } from 'react'
import { crosswordApi } from '../api/crosswordApi.js'

function GameComplete({ gameState, onNewGame, onViewLeaderboard, onLogout }) {
  const [shareData, setShareData] = useState(null)
  const [sharing, setSharing] = useState(false)

  const handleShare = async () => {
    if (!gameState.sessionId) return
    
    try {
      setSharing(true)
      const response = await crosswordApi.shareGame(gameState.sessionId)
      setShareData(response)
    } catch (err) {
      console.error('Failed to generate share data:', err)
    } finally {
      setSharing(false)
    }
  }

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text).then(() => {
      alert('Copied to clipboard!')
    }).catch(() => {
      alert('Failed to copy to clipboard')
    })
  }

  const finalScore = gameState.finalScore || gameState.score
  const wordsCompleted = gameState.completedWords?.length || 0
  const totalWords = (gameState.clues?.across?.length || 0) + (gameState.clues?.down?.length || 0)
  const completionPercentage = totalWords > 0 ? Math.round((wordsCompleted / totalWords) * 100) : 0

  return (
    <div className="game-complete-overlay">
      <div className="game-complete-modal">
        <div className="complete-header">
          <h2>🎉 Game Complete!</h2>
          <p className="complete-subtitle">
            {gameState.isTimeUp ? "Time's up!" : "Well done!"}
          </p>
        </div>

        <div className="complete-stats">
          <div className="stat-item">
            <span className="stat-label">Final Score</span>
            <span className="stat-value">{finalScore.toFixed(1)}</span>
          </div>
          
          <div className="stat-item">
            <span className="stat-label">Words Completed</span>
            <span className="stat-value">{wordsCompleted}/{totalWords}</span>
          </div>
          
          <div className="stat-item">
            <span className="stat-label">Completion</span>
            <span className="stat-value">{completionPercentage}%</span>
          </div>
          
          {gameState.completion_time && (
            <div className="stat-item">
              <span className="stat-label">Time Taken</span>
              <span className="stat-value">
                {Math.floor(gameState.completion_time / 60)}:
                {(gameState.completion_time % 60).toString().padStart(2, '0')}
              </span>
            </div>
          )}
        </div>

        <div className="complete-actions">
          <button
            className="btn btn-primary"
            onClick={onNewGame}
          >
            🎮 New Game
          </button>
          
          <button
            className="btn btn-secondary"
            onClick={onViewLeaderboard}
          >
            🏆 Leaderboard
          </button>
          
          <button
            className="btn btn-info"
            onClick={handleShare}
            disabled={sharing}
          >
            📱 {sharing ? 'Generating...' : 'Share'}
          </button>
        </div>

        {shareData && (
          <div className="share-section">
            <h3>Share Your Results</h3>
            <div className="share-content">
              <div className="share-text">
                <pre>{shareData.share_text}</pre>
                <button
                  className="btn btn-sm btn-outline"
                  onClick={() => copyToClipboard(shareData.share_text)}
                >
                  Copy Text
                </button>
              </div>
              
              {shareData.share_pattern && (
                <div className="share-pattern">
                  <pre>{shareData.share_pattern}</pre>
                  <button
                    className="btn btn-sm btn-outline"
                    onClick={() => copyToClipboard(shareData.share_pattern)}
                  >
                    Copy Pattern
                  </button>
                </div>
              )}
            </div>
          </div>
        )}

        <div className="complete-footer">
          <button
            className="btn btn-sm btn-outline"
            onClick={onLogout}
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  )
}

export default GameComplete