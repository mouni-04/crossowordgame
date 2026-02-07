import { useState, useEffect, useCallback } from 'react'
import PopupMessage from '../components/PopupMessage.jsx'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'
import { crosswordApi } from '../api/crosswordApi.js'
import CrosswordGrid from '../components/CrosswordGrid.jsx'
import CrosswordClues from '../components/CrosswordClues.jsx'
import GameTimer from '../components/GameTimer.jsx'
import GameControls from '../components/GameControls.jsx'
import GameComplete from '../components/GameComplete.jsx'

function CrosswordGame() {
  const navigate = useNavigate()
  const { user, member, signOut } = useAuth()
  const [gameState, setGameState] = useState({
    sessionId: null,
    grid: null,
    clues: { across: [], down: [] },
    currentAnswers: {},
    pencilMarks: {},
    completedWords: [],
    score: 0,
    timeRemaining: 0,
    isCompleted: false,
    isTimeUp: false
  })
  const [selectedCell, setSelectedCell] = useState({ row: null, col: null })
  const [selectedWord, setSelectedWord] = useState({ number: null, direction: null })
  const [isPencilMode, setIsPencilMode] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showComplete, setShowComplete] = useState(false)
  const [popup, setPopup] = useState({ show: false, type: 'info', message: '' })

  // Initialize game
  useEffect(() => {
    startNewGame()
  }, [])

  // Auto-save game state periodically
  useEffect(() => {
    if (gameState.sessionId && !gameState.isCompleted) {
      const interval = setInterval(() => {
        fetchGameState()
      }, 10000) // Every 10 seconds
      
      return () => clearInterval(interval)
    }
  }, [gameState.sessionId, gameState.isCompleted])

  const startNewGame = async () => {
    try {
      setLoading(true)
      const response = await crosswordApi.startGame()
      // Ensure grid_data is parsed (API sometimes returns it as a JSON string)
      const rawGrid = response.grid || {}
      let parsedGridData = rawGrid.grid_data
      if (parsedGridData && typeof parsedGridData === 'string') {
        try {
          parsedGridData = JSON.parse(parsedGridData)
        } catch (e) {
          // ignore parse error and continue with raw data
        }
      }

      const gridWithClues = {
        ...rawGrid,
        grid_data: parsedGridData,
        // expose black_boxes at top-level for ease-of-use
        black_boxes: parsedGridData?.black_boxes || rawGrid.black_boxes || [],
        clues: response.clues
      }
      // set state without debug logging
      setGameState(prev => ({
        ...prev,
        sessionId: response.session_id,
        grid: gridWithClues,
        clues: response.clues,
        timeRemaining: response.time_limit
      }))
      setError(null)
    } catch (err) {
      setError('Failed to start game: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchGameState = async () => {
    if (!gameState.sessionId) return
    
    try {
      const response = await crosswordApi.getGameState(gameState.sessionId)
      setGameState(prev => ({
        ...prev,
        currentAnswers: response.current_answers || {},
        pencilMarks: response.pencil_marks || {},
        completedWords: response.completed_words || [],
        score: response.score || 0,
        timeRemaining: response.time_remaining || 0,
        isCompleted: response.is_completed || false,
        isTimeUp: response.is_time_up || false
      }))
      
      if (response.is_completed || response.is_time_up) {
        setShowComplete(true)
      }
    } catch (err) {
      console.error('Failed to fetch game state:', err)
    }
  }

  const updateCell = async (row, col, value) => {
    if (gameState.isCompleted || gameState.isTimeUp) return

    try {
      await crosswordApi.updateCell(gameState.sessionId, row, col, value, isPencilMode)
      
      // Update local state immediately for better UX
      const cellKey = `${row},${col}`
      if (isPencilMode) {
        setGameState(prev => ({
          ...prev,
          pencilMarks: { ...prev.pencilMarks, [cellKey]: value }
        }))
      } else {
        setGameState(prev => ({
          ...prev,
          currentAnswers: { ...prev.currentAnswers, [cellKey]: value },
          pencilMarks: { ...prev.pencilMarks, [cellKey]: undefined }
        }))
      }
    } catch (err) {
      console.error('Failed to update cell:', err)
    }
  }

  const checkWord = async (wordNumber, direction) => {
    if (gameState.isCompleted || gameState.isTimeUp) return;
    try {
      const response = await crosswordApi.validateWord(gameState.sessionId, wordNumber, direction);
      if (response.is_correct) {
        setGameState(prev => ({
          ...prev,
          completedWords: [...prev.completedWords, `${wordNumber}_${direction}`]
        }));
        setPopup({
          show: true,
          type: 'success',
          message: `Yahoo! This is correct. "${response.word || ''}" +1 point. Total: ${response.total_points || ''}`
        });
        await fetchGameState();
      } else {
        setPopup({
          show: true,
          type: 'error',
          message: response.error ? `Oops! ${response.error}` : 'Sorry, that is not correct.'
        });
      }
      return response;
    } catch (err) {
      setPopup({
        show: true,
        type: 'error',
        message: 'Failed to check word. Please try again.'
      });
      console.error('Failed to check word:', err);
      return { is_correct: false, error: err.message };
    }
  };

  const completeGame = async () => {
    if (!gameState.sessionId) return

    try {
      const response = await crosswordApi.completeGame(gameState.sessionId)
      setGameState(prev => ({
        ...prev,
        isCompleted: true,
        finalScore: response.final_score
      }))
      setShowComplete(true)
      return response
    } catch (err) {
      console.error('Failed to complete game:', err)
    }
  }

  const handleCellClick = (clickedRow, clickedCol) => {
    setSelectedCell({ row: clickedRow, col: clickedCol })
    
    // Find word that contains this cell
    const findWordForCell = (clues, cellRow, cellCol) => {
      for (const clue of clues) {
        const startRow = clue.start_row ?? clue.row ?? 0
        const startCol = clue.start_col ?? clue.col ?? 0
        const length = clue.length || 0
        const direction = clue.direction

        if (direction === 'across') {
          if (cellRow === startRow && cellCol >= startCol && cellCol < startCol + length) {
            return { number: clue.number, direction: 'across' }
          }
        } else {
          if (cellCol === startCol && cellRow >= startRow && cellRow < startRow + length) {
            return { number: clue.number, direction: 'down' }
          }
        }
      }
      return null
    }

    const allClues = [...gameState.clues.across, ...gameState.clues.down]
    const word = findWordForCell(allClues, clickedRow, clickedCol)
    if (word) {
      setSelectedWord(word)
    }
  }

  const handleKeyPress = (key) => {
    if (selectedCell.row === null || selectedCell.col === null) return
    
    if (key.match(/[A-Za-z]/)) {
      updateCell(selectedCell.row, selectedCell.col, key.toUpperCase())
      // Auto-move to next cell after a short delay to ensure state updates
      setTimeout(() => {
        moveToNextCell()
      }, 10)
    } else if (key === 'Backspace' || key === 'Delete') {
      updateCell(selectedCell.row, selectedCell.col, '')
    }
  }

  const moveToNextCell = () => {
    const { row, col } = selectedCell
    if (row === null || col === null) return

    let direction = selectedWord.direction
    
    // If direction not set, try to determine it - prefer across
    if (!direction) {
      direction = 'across'
    }

    let nextRow = row
    let nextCol = col

    // Calculate next cell position
    if (direction === 'across') {
      nextCol = col + 1
    } else {
      nextRow = row + 1
    }

    // Check bounds
    if (nextRow >= 9 || nextCol >= 9) {
      return
    }

    // Get black boxes
    const blackBoxes = gameState.grid?.black_boxes || []
    const nextCellIndex = nextRow * 9 + nextCol

    // Don't move to black box
    if (blackBoxes.includes(nextCellIndex)) {
      return
    }

    // Check if still in same word
    const allClues = [...gameState.clues.across, ...gameState.clues.down]
    
    // Find the current word/clue
    let currentClue = null
    if (selectedWord.number && selectedWord.direction) {
      currentClue = allClues.find(
        c => c.number === selectedWord.number && c.direction === selectedWord.direction
      )
    }

    // If we couldn't find the word by number, find any word that contains current cell
    if (!currentClue) {
      for (const clue of allClues) {
        if (clue.direction === direction) {
          const startRow = clue.start_row ?? clue.row ?? 0
          const startCol = clue.start_col ?? clue.col ?? 0
          const length = clue.length || 0

          if (direction === 'across') {
            if (row === startRow && col >= startCol && col < startCol + length) {
              currentClue = clue
              break
            }
          } else {
            if (col === startCol && row >= startRow && row < startRow + length) {
              currentClue = clue
              break
            }
          }
        }
      }
    }

    if (!currentClue) {
      return
    }

    const startRow = currentClue.start_row ?? currentClue.row ?? 0
    const startCol = currentClue.start_col ?? currentClue.col ?? 0
    const length = currentClue.length || 0

    let isInWord = false
    if (direction === 'across') {
      isInWord = nextRow === startRow && nextCol >= startCol && nextCol < startCol + length
    } else {
      isInWord = nextCol === startCol && nextRow >= startRow && nextRow < startRow + length
    }

    if (isInWord) {
      setSelectedCell({ row: nextRow, col: nextCol })
    }
  }

  const handleLogout = async () => {
    await signOut()
    navigate('/login')
  }

  if (loading) {
    return (
      <div className="crossword-loading">
        <div className="loading-spinner"></div>
        <p>Loading crossword...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="crossword-error">
        <h2>Error</h2>
        <p>{error}</p>
        <button onClick={startNewGame} className="btn btn-primary">
          Try Again
        </button>
      </div>
    )
  }

  if (showComplete) {
    return (
      <GameComplete
        gameState={gameState}
        onNewGame={startNewGame}
        onViewLeaderboard={() => navigate('/leaderboard')}
        onLogout={handleLogout}
      />
    )
  }

  return (
    <div className="crossword-game">
      <PopupMessage
        show={popup.show}
        type={popup.type}
        message={popup.message}
        onClose={() => setPopup(p => ({ ...p, show: false }))}
      />
      <header className="game-header">
        <div className="game-info">
          <h1>{gameState.grid?.name || 'Crossword Puzzle'}</h1>
          <div className="game-stats">
            <span className="score">Score: {gameState.score}</span>
            <span className="completed">
              Words: {gameState.completedWords.length}/{gameState.clues.across.length + gameState.clues.down.length}
            </span>
          </div>
        </div>
        
        <div className="game-controls-header">
          <GameTimer timeRemaining={gameState.timeRemaining} />
          <div className="user-menu">
            <span>Team {user?.team_no} - {member?.name}</span>
            <button onClick={handleLogout} className="btn btn-sm btn-outline">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="game-main">
        <div className="game-board">
          <CrosswordGrid
            grid={gameState.grid}
            currentAnswers={gameState.currentAnswers}
            pencilMarks={gameState.pencilMarks}
            completedWords={gameState.completedWords}
            selectedCell={selectedCell}
            selectedWord={selectedWord}
            onCellClick={handleCellClick}
            onKeyPress={handleKeyPress}
          />
          
          <GameControls
            isPencilMode={isPencilMode}
            onTogglePencil={() => setIsPencilMode(!isPencilMode)}
            onCheckWord={() => {
              if (selectedWord.number && selectedWord.direction) {
                checkWord(selectedWord.number, selectedWord.direction)
              }
            }}
            onCompleteGame={completeGame}
            disabled={gameState.isCompleted || gameState.isTimeUp}
          />
        </div>

        <div className="game-clues">
          <CrosswordClues
            clues={gameState.clues}
            completedWords={gameState.completedWords}
            selectedWord={selectedWord}
            onClueClick={(number, direction) => setSelectedWord({ number, direction })}
          />
        </div>
      </main>
    </div>
  )
}

export default CrosswordGame