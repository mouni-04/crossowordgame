import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'
import ThemeToggle from '../components/ThemeToggle.jsx'

function GameResults() {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, member } = useAuth()
  
  const results = location.state || {
    score: 0,
    timeBonus: 0,
    finalScore: 0,
    wordsCompleted: 0,
    completionTime: 0
  }

  return (
    <div style={{ 
      minHeight: '100vh', 
      backgroundColor: 'var(--bg-primary)', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      fontFamily: 'Arial, sans-serif',
      transition: 'background-color 0.3s ease',
      position: 'relative',
      padding: '20px'
    }}>
      <ThemeToggle />
      <div style={{
        backgroundColor: 'var(--card-bg)',
        padding: '40px',
        borderRadius: '12px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        textAlign: 'center',
        maxWidth: '500px',
        width: '90%',
        transition: 'all 0.3s ease'
      }}>
        <h1 style={{ color: '#3377FF', marginBottom: '30px', fontSize: '32px' }}>
          🎉 Game Complete!
        </h1>
        
        <div style={{ marginBottom: '30px' }}>
          <p style={{ fontSize: '18px', color: 'var(--text-secondary)', marginBottom: '20px' }}>
            Well done, {member?.name}! Here are your results:
          </p>
        </div>

        <div style={{
          backgroundColor: 'var(--bg-secondary)',
          padding: '25px',
          borderRadius: '8px',
          marginBottom: '30px',
          transition: 'all 0.3s ease'
        }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', textAlign: 'left' }}>
            <div>
              <strong style={{ color: '#3377FF' }}>Words Completed:</strong>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: 'var(--text-primary)' }}>{results.score}</div>
            </div>
            
            <div>
              <strong style={{ color: '#3377FF' }}>Time Bonus:</strong>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#28a745' }}>+{results.timeBonus.toFixed(1)}</div>
            </div>
            
            <div style={{ gridColumn: '1 / -1', textAlign: 'center', marginTop: '15px', paddingTop: '15px', borderTop: '2px solid #3377FF' }}>
              <strong style={{ color: '#3377FF', fontSize: '18px' }}>Final Score:</strong>
              <div style={{ fontSize: '36px', fontWeight: 'bold', color: '#3377FF' }}>{results.finalScore.toFixed(1)}</div>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '15px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <button
            onClick={() => navigate('/game')}
            style={{
              padding: '12px 24px',
              backgroundColor: '#3377FF',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '16px',
              fontWeight: 'bold'
            }}
          >
            🎮 Play Again
          </button>
          
          <button
            onClick={() => navigate('/leaderboard')}
            style={{
              padding: '12px 24px',
              backgroundColor: '#28a745',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '16px',
              fontWeight: 'bold'
            }}
          >
            🏆 Leaderboard
          </button>
          
          <button
            onClick={() => navigate('/landing')}
            style={{
              padding: '12px 24px',
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '16px',
              fontWeight: 'bold'
            }}
          >
            🏠 Home
          </button>
        </div>
      </div>
    </div>
  )
}

export default GameResults