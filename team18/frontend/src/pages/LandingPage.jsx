import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'
import ThemeToggle from '../components/ThemeToggle.jsx'

function LandingPage() {
  const navigate = useNavigate()
  const { user, member, signOut } = useAuth()
  const [menuOpen, setMenuOpen] = useState(false)
  const menuRef = useRef(null)

  useEffect(() => {
    function onDocMouseDown(e) {
      if (!menuRef.current) return
      if (!menuRef.current.contains(e.target)) {
        setMenuOpen(false)
      }
    }

    document.addEventListener('mousedown', onDocMouseDown)
    return () => document.removeEventListener('mousedown', onDocMouseDown)
  }, [])

  async function onLogout() {
    await signOut()
    navigate('/login')
  }

  return (
    <div className="landing-shell">
      <div className="landing-topbar">
        <div className="landing-team">Team No: {user?.team_no ?? '--'}</div>
        <ThemeToggle />

        <div className="dropdown" ref={menuRef}>
          <button
            className="landing-userbtn"
            type="button"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((v) => !v)}
          >
            <i className="bi bi-person-circle" />
          </button>

          <ul
            className={`dropdown-menu dropdown-menu-end landing-dropdown${menuOpen ? ' show' : ''}`}
          >
            <li className="px-3 pt-2 pb-1">
              <div className="landing-userline">
                <i className="bi bi-person-circle" />
                <div>
                  <div className="landing-username">{member?.name || '--'}</div>
                  <div className="landing-userdetail">{member?.email || '--'}</div>
                  <div className="landing-userdetail">{member?.phone || '--'}</div>
                </div>
              </div>
            </li>
            <li>
              <hr className="dropdown-divider" />
            </li>
            <li className="px-3 pb-3">
              <button className="btn btn-danger w-100" type="button" onClick={onLogout}>
                Logout
              </button>
            </li>
          </ul>
        </div>
      </div>

      <main className="landing-center" aria-live="polite">
        <h1 className="landing-title">Welcome to Crossword Challenge</h1>
        <p className="landing-subtitle">Test your word skills in this classic crossword puzzle game.</p>
        
        <div className="game-actions">
          <button 
            className="cta-btn"
            onClick={() => navigate('/game')}
          >
            🎮 Start Playing
          </button>
          
          <button 
            className="cta-btn"
            onClick={() => navigate('/leaderboard')}
            style={{ marginLeft: '16px', backgroundColor: 'var(--primary)', color: 'var(--white)' }}
          >
            🏆 View Leaderboard
          </button>
        </div>
        
        <div className="game-info">
          <div className="info-card">
            <h3>How to Play</h3>
            <ul>
              <li>Fill the 9×9 grid using the provided clues</li>
              <li>Words intersect - letters must work for both across and down</li>
              <li>Use pencil mode for tentative answers</li>
              <li>Complete within the time limit for bonus points</li>
            </ul>
          </div>
          
          <div className="info-card">
            <h3>Scoring</h3>
            <ul>
              <li>+1 point for each correct word</li>
              <li>+0.1 points per second remaining</li>
              <li>No negative marking</li>
              <li>Compete for the top spot!</li>
            </ul>
          </div>
        </div>
      </main>
    </div>
  )
}

export default LandingPage
