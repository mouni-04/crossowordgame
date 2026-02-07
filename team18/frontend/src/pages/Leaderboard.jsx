import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'
import ThemeToggle from '../components/ThemeToggle.jsx'
import { crosswordApi } from '../api/crosswordApi.js'

function Leaderboard() {
  const navigate = useNavigate()
  const { user, member, signOut } = useAuth()
  const [leaderboard, setLeaderboard] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const dropdownRef = useRef(null)
  const [filter, setFilter] = useState('best') // 'best', 'latest', 'all'
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [lastUpdateTime, setLastUpdateTime] = useState(null)

  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (dropdownRef.current && !event.target.closest('.dropdown-wrapper')) {
        setDropdownOpen(false)
      }
    }
    if (dropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside)
    } else {
      document.removeEventListener('mousedown', handleClickOutside)
    }
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [dropdownOpen])

  // Fetch leaderboard on mount and when filter changes
  useEffect(() => {
    fetchLeaderboard()
  }, [filter])

  // Auto-refresh leaderboard every 10 seconds if enabled
  useEffect(() => {
    if (!autoRefresh) return

    const interval = setInterval(() => {
      fetchLeaderboard()
    }, 10000) // Refresh every 10 seconds

    return () => clearInterval(interval)
  }, [autoRefresh, filter])

  const fetchLeaderboard = async () => {
    try {
      setLoading(true)
      
      // Fetch leaderboard from backend API with filter
      let response
      switch (filter) {
        case 'all':
          response = await crosswordApi.getAllLeaderboard(100)
          break
        case 'latest':
          response = await crosswordApi.getLatestLeaderboard(100)
          break
        case 'best':
        default:
          response = await crosswordApi.getBestLeaderboard(100)
      }
      
      if (response && response.length > 0) {
        setLeaderboard(response)
      } else {
        setLeaderboard([])
      }
      
      setError(null)
      setLastUpdateTime(new Date())
    } catch (err) {
      console.error('Leaderboard error:', err)
      setError('Failed to load leaderboard from server')
      setLeaderboard([])
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = async () => {
    await signOut()
    navigate('/login')
  }

  const formatTime = (seconds) => {
    if (!seconds) return '--'
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getRankIcon = (rank) => {
    switch (rank) {
      case 1: return '🥇'
      case 2: return '🥈'
      case 3: return '🥉'
      default: return `#${rank}`
    }
  }

  const formatLastUpdate = () => {
    if (!lastUpdateTime) return 'never'
    const now = new Date()
    const diff = Math.floor((now - lastUpdateTime) / 1000)
    if (diff < 60) return `${diff}s ago`
    return `${Math.floor(diff / 60)}m ago`
  }

  if (loading && leaderboard.length === 0) {
    return (
      <div className="leaderboard-loading">
        <div className="loading-spinner"></div>
        <p>Loading leaderboard...</p>
      </div>
    )
  }

  if (error && leaderboard.length === 0) {
    return (
      <div className="leaderboard-error">
        <h2>Error</h2>
        <p>{error}</p>
        <button onClick={fetchLeaderboard} className="btn btn-primary">
          Try Again
        </button>
      </div>
    )
  }

  return (
    <div className="leaderboard-page">
      <header className="leaderboard-header" style={{ background: 'var(--card-bg)', borderBottom: '1px solid var(--border-color)', padding: '0 0 0 0', marginBottom: 32, transition: 'all 0.3s ease' }}>
        <div className="header-content" style={{ padding: '32px 0 16px 48px' }}>
          <h1 style={{ margin: 0, fontFamily: 'Inter, sans-serif', fontWeight: 700, fontSize: 36, color: 'var(--primary-dark)', letterSpacing: '-1px' }}>🏆 Leaderboard</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: 18, fontWeight: 500, margin: '8px 0 0 2px' }}>Top crossword puzzle solvers</p>
        </div>
        <div className="header-actions" style={{ display: 'flex', alignItems: 'center', gap: '18px', position: 'absolute', top: 32, right: 48 }}>
          <ThemeToggle />
          <button 
            onClick={() => navigate('/')} 
            className="cta-btn"
            style={{ minWidth: 90, fontSize: 16, boxShadow: '0 2px 8px rgba(51,119,255,0.08)' }}
          >
            <span role="img" aria-label="home">🏠</span> Home
          </button>
          <div className="dropdown-wrapper" ref={dropdownRef} style={{ position: 'relative' }}>
            <button 
              className="landing-userbtn"
              style={{
                width: 'auto',
                height: 'auto',
                border: 'none',
                background: 'none',
                padding: 0,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--primary-dark)'
              }}
              onClick={() => setDropdownOpen((open) => !open)}
              aria-label="Profile menu"
            >
              <svg width="36" height="36" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style={{ display: 'block' }}>
                <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" fill="#3377FF" />
              </svg>
              <span style={{ fontSize: 20, marginLeft: 6, color: 'var(--primary-dark)' }}>{dropdownOpen ? '▲' : '▼'}</span>
            </button>
            {dropdownOpen && (
              <div className="landing-dropdown" style={{
                position: 'absolute',
                right: 0,
                top: '110%',
                background: 'var(--white)',
                border: '1.5px solid var(--primary-light)',
                borderRadius: 12,
                boxShadow: '0 4px 16px rgba(51,119,255,0.10)',
                minWidth: 220,
                zIndex: 10,
                padding: 0
              }}>
                <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--light-2)', fontWeight: 600, color: 'var(--primary-dark)', fontFamily: 'Inter, sans-serif', fontSize: 16 }}>
                  <div style={{ fontSize: 15, marginBottom: 2 }}>Team {user?.team_no}</div>
                  <div style={{ fontSize: 14, color: 'var(--dark-2)' }}>{member?.name}</div>
                </div>
                <button 
                  onClick={handleLogout} 
                  style={{
                    width: '100%',
                    padding: '14px 20px',
                    background: 'none',
                    border: 'none',
                    textAlign: 'left',
                    cursor: 'pointer',
                    color: 'var(--error)',
                    fontWeight: 600,
                    borderRadius: '0 0 12px 12px',
                    fontSize: 15
                  }}
                >
                  Logout
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="leaderboard-main">
        {/* Filter Controls */}
        <div style={{ 
          display: 'flex', 
          gap: '12px', 
          marginBottom: '24px', 
          alignItems: 'center',
          padding: '0 48px',
          flexWrap: 'wrap'
        }}>
          <div style={{ display: 'flex', gap: '8px' }}>
            {['best', 'latest', 'all'].map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                style={{
                  padding: '8px 16px',
                  borderRadius: '8px',
                  border: 'none',
                  background: filter === f ? 'var(--primary-dark)' : 'var(--card-bg)',
                  color: filter === f ? 'white' : 'var(--text-primary)',
                  cursor: 'pointer',
                  fontWeight: 600,
                  fontSize: '14px',
                  transition: 'all 0.2s ease'
                }}
              >
                {f === 'best' && '⭐ Best Scores'}
                {f === 'latest' && '🕐 Latest Attempts'}
                {f === 'all' && '📊 All Attempts'}
              </button>
            ))}
          </div>

          <div style={{ marginLeft: 'auto', display: 'flex', gap: '12px', alignItems: 'center' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '14px', color: 'var(--text-secondary)' }}>
              <input 
                type="checkbox" 
                checked={autoRefresh} 
                onChange={(e) => setAutoRefresh(e.target.checked)}
                style={{ cursor: 'pointer' }}
              />
              Auto-refresh
            </label>
            <span style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
              Updated {formatLastUpdate()}
            </span>
          </div>
        </div>

        {leaderboard.length === 0 ? (
          <div className="no-scores" style={{ textAlign: 'center', padding: '60px 20px' }}>
            <p style={{ fontSize: '18px', color: 'var(--text-secondary)', marginBottom: '20px' }}>No scores yet. Be the first to complete a crossword!</p>
            <button 
              onClick={() => navigate('/game')} 
              className="btn btn-primary"
            >
              Start Playing
            </button>
          </div>
        ) : (
          <div className="leaderboard-table" style={{ padding: '0 48px' }}>
            <div className="table-header" style={{ 
              display: 'grid', 
              gridTemplateColumns: '60px 80px 150px 80px 100px 80px 120px',
              gap: '16px',
              padding: '16px',
              background: 'var(--card-bg)',
              borderRadius: '12px 12px 0 0',
              borderBottom: '2px solid var(--border-color)',
              fontWeight: 700,
              fontSize: '14px',
              color: 'var(--text-secondary)'
            }}>
              <div>Rank</div>
              <div>Team</div>
              <div>Player</div>
              <div>Score</div>
              <div>Words</div>
              <div>Time</div>
              <div>Date</div>
            </div>
            
            <div className="table-body">
              {leaderboard.map((entry, index) => {
                const finalScore = entry.final_score ?? entry.score ?? 0
                const createdAt = entry.completed_at ?? entry.created_at ?? null
                const wordsCompleted = entry.words_completed ?? entry.wordsCompleted ?? 0
                const totalWords = entry.total_words ?? entry.totalWords ?? 0
                const completionTime = entry.completion_time ?? entry.completionTime ?? entry.best_completion_time ?? 0
                const isCurrentUser = entry.team_no === user?.team_no

                return (
                  <div 
                    key={`${entry.rank}-${index}`}
                    style={{
                      display: 'grid',
                      gridTemplateColumns: '60px 80px 150px 80px 100px 80px 120px',
                      gap: '16px',
                      padding: '16px',
                      background: isCurrentUser ? 'rgba(51, 119, 255, 0.05)' : 'transparent',
                      borderBottom: '1px solid var(--border-color)',
                      alignItems: 'center',
                      transition: 'background 0.2s ease',
                      fontSize: '14px'
                    }}
                    onMouseEnter={(e) => {
                      if (!isCurrentUser) e.currentTarget.style.background = 'var(--light-2)'
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.background = isCurrentUser ? 'rgba(51, 119, 255, 0.05)' : 'transparent'
                    }}
                  >
                    <div style={{ fontSize: '20px', fontWeight: 700 }}>{getRankIcon(entry.rank)}</div>
                    <div style={{ color: 'var(--text-secondary)', fontWeight: 600 }}>Team {entry.team_no || '--'}</div>
                    <div style={{ fontWeight: 600, color: isCurrentUser ? 'var(--primary-dark)' : 'var(--text-primary)' }}>
                      {entry.player_name}
                    </div>
                    <div style={{ fontWeight: 700, color: 'var(--primary-dark)', fontSize: '16px' }}>
                      {Number(finalScore).toFixed(1)}
                    </div>
                    <div style={{ color: 'var(--text-secondary)' }}>
                      {wordsCompleted}/{totalWords}
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontFamily: 'monospace' }}>
                      {formatTime(completionTime)}
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '12px' }}>
                      {createdAt ? new Date(createdAt).toLocaleDateString() : '--'}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default Leaderboard