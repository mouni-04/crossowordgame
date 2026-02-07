function CrosswordClues({ clues, completedWords, selectedWord, onClueClick }) {
  const isWordCompleted = (number, direction) => {
    return completedWords.includes(`${number}_${direction}`)
  }

  const isWordSelected = (number, direction) => {
    return selectedWord.number === number && selectedWord.direction === direction
  }

  const renderClueList = (clueList, direction) => {
    return (
      <div className={`clues-section clues-${direction}`}>
        <h3>{direction.charAt(0).toUpperCase() + direction.slice(1)}</h3>
        <div className="clues-list">
          {clueList.map((clue) => (
            <div
              key={`${clue.number}-${direction}`}
              className={`clue-item ${
                isWordCompleted(clue.number, direction) ? 'completed' : ''
              } ${
                isWordSelected(clue.number, direction) ? 'selected' : ''
              }`}
              onClick={() => onClueClick(clue.number, direction)}
            >
              <span className="clue-number">{clue.number}</span>
              <span className="clue-text">{clue.clue_text}</span>
              {isWordCompleted(clue.number, direction) && (
                <span className="clue-check">✓</span>
              )}
            </div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="crossword-clues">
      {renderClueList(clues.across, 'across')}
      {renderClueList(clues.down, 'down')}
    </div>
  )
}

export default CrosswordClues