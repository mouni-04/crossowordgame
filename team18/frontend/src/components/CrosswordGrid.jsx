import { useEffect, useRef } from 'react'

function CrosswordGrid({ 
  grid, 
  currentAnswers, 
  pencilMarks, 
  completedWords, 
  selectedCell, 
  selectedWord,
  onCellClick, 
  onKeyPress 
}) {
  const gridRef = useRef(null)

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return
      
      e.preventDefault()
      onKeyPress(e.key)
    }

    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [onKeyPress])

  if (!grid) {
    return <div className="crossword-grid-loading">Loading grid...</div>
  }

  // Normalize clue start positions (support both naming conventions)
  const getClueStartRow = (clue) => clue.start_row ?? clue.row ?? 0
  const getClueStartCol = (clue) => clue.start_col ?? clue.col ?? 0

  // Compute blackBoxes from either format
  // Backend sends: grid.black_boxes (direct property)
  // Alternative format: grid.grid_data.black_boxes (nested in grid_data)
  let blackBoxes = []
  
  if (grid.black_boxes && Array.isArray(grid.black_boxes)) {
    // Direct format from backend
    blackBoxes = grid.black_boxes
  } else if (grid.grid_data?.black_boxes && Array.isArray(grid.grid_data.black_boxes)) {
    // Nested format
    blackBoxes = grid.grid_data.black_boxes
  } else if (grid.grid_data && typeof grid.grid_data === 'object') {
    // Fallback: try to parse grid_data structure
    Object.keys(grid.grid_data).forEach(key => {
      const cell = grid.grid_data[key]
      if (cell?.blocked || cell?.blocked === true) {
        const [r, c] = key.split('_').map(Number)
        if (!isNaN(r) && !isNaN(c)) {
          blackBoxes.push(r * 9 + c)
        }
      }
    })
  } else {
    // no black boxes found; proceed with empty list
  }

  const isWordHighlighted = (row, col) => {
    if (!selectedWord.number || !selectedWord.direction) return false
    
    const clueList = grid.clues?.[selectedWord.direction] || []
    const clue = clueList.find(c => c.number === selectedWord.number)
    if (!clue) return false
    
    const start_Row = getClueStartRow(clue)
    const start_Col = getClueStartCol(clue)
    const length = clue.length || 0
    
    if (selectedWord.direction === 'across') {
      return row === start_Row && col >= start_Col && col < start_Col + length
    } else {
      return col === start_Col && row >= start_Row && row < start_Row + length
    }
  }

  const getCellNumber = (row, col) => {
    const allClues = [...(grid.clues?.across || []), ...(grid.clues?.down || [])]
    const startingClue = allClues.find(clue =>
      getClueStartRow(clue) === row && getClueStartCol(clue) === col
    )
    return startingClue ? startingClue.number : null
  }

  const getCellClass = (row, col) => {
    const cellKey = `${row}_${col}`;
    const cellIndex = row * 9 + col;
    const isSelected = selectedCell.row === row && selectedCell.col === col;
    const isHighlighted = isWordHighlighted(row, col);
    const isBlocked = blackBoxes.includes(cellIndex);
    const hasNumber = !isBlocked && getCellNumber(row, col) !== null;
    const hasAnswer = currentAnswers[`${row},${col}`];
    const hasPencil = pencilMarks[`${row},${col}`];

    let classes = ['crossword-cell'];
    if (isBlocked) classes.push('blocked');
    if (isSelected) classes.push('selected');
    if (isHighlighted) classes.push('highlighted');
    if (hasNumber) classes.push('numbered');
    if (hasAnswer) classes.push('filled');
    if (hasPencil) classes.push('pencil');
    return classes.join(' ');
  };

  const renderCell = (row, col) => {
    const cellIndex = row * 9 + col;
    const answerKey = `${row},${col}`;
    const answer = currentAnswers[answerKey] || '';
    const pencil = pencilMarks[answerKey] || '';
    const cellNumber = getCellNumber(row, col);

    if (blackBoxes.includes(cellIndex)) {
      return (
        <div
          key={`${row}-${col}`}
          className={getCellClass(row, col)}
        />
      );
    }

    return (
      <div
        key={`${row}-${col}`}
        className={getCellClass(row, col)}
        onClick={() => onCellClick(row, col)}
        tabIndex={0}
      >
        {cellNumber && (
          <span className="cell-number">{cellNumber}</span>
        )}
        <span className="cell-answer">{answer}</span>
        {pencil && !answer && (
          <span className="cell-pencil">{pencil}</span>
        )}
      </div>
    );
  };

  return (
    <div className="crossword-grid-container">
      <div 
        ref={gridRef}
        className="crossword-grid"
        tabIndex={0}
      >
        {Array.from({ length: 9 }, (_, row) =>
          Array.from({ length: 9 }, (_, col) => renderCell(row, col))
        )}
      </div>
    </div>
  )
}

export default CrosswordGrid