function GameControls({ 
  isPencilMode, 
  onTogglePencil, 
  onCheckWord, 
  onCompleteGame, 
  disabled 
}) {
  return (
    <div className="game-controls">
      <div className="control-group">
        <button
          className={`btn btn-sm ${isPencilMode ? 'btn-primary' : 'btn-secondary'}`}
          onClick={onTogglePencil}
          disabled={disabled}
          title="Toggle pencil mode for tentative answers"
        >
          ✏️ Pencil {isPencilMode ? 'ON' : 'OFF'}
        </button>
        
        <button
          className="btn btn-sm btn-info"
          onClick={onCheckWord}
          disabled={disabled}
          title="Check the currently selected word"
        >
          ✓ Check Word
        </button>
      </div>
      
      <div className="control-group">
        <button
          className="btn btn-sm btn-success"
          onClick={onCompleteGame}
          disabled={disabled}
          title="Complete the game and see final score"
        >
          🏁 Complete Game
        </button>
      </div>
    </div>
  )
}

export default GameControls