import { useState, useEffect } from 'react'
import PopupMessage from '../components/PopupMessage.jsx'
import ThemeToggle from '../components/ThemeToggle.jsx'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext.jsx'

function SimpleCrosswordGame() {
  const navigate = useNavigate()
  const { user, member, signOut } = useAuth()
  const [currentGrid, setCurrentGrid] = useState(0)
  const [grid, setGrid] = useState(null)
  const [clues, setClues] = useState({ across: [], down: [] })
  const [answers, setAnswers] = useState({})
  const [correctAnswers, setCorrectAnswers] = useState({})
  const [selectedCell, setSelectedCell] = useState({ row: null, col: null })
  // Popup state
  const [popup, setPopup] = useState({ show: false, type: 'info', message: '' })
  const showPopup = (message, type = 'info', duration = 2000) => {
    setPopup({ show: true, type, message })
    if (duration > 0) {
      setTimeout(() => setPopup(p => ({ ...p, show: false })), duration)
    }
  }
  const closePopup = () => setPopup(p => ({ ...p, show: false }))
    const [highlightedCells, setHighlightedCells] = useState({}) // { 'r,c': 'correct'|'incorrect' }
  // Clear highlights when a new grid is loaded
  useEffect(() => {
    setHighlightedCells({})
  }, [grid])
  // ===== 3×3 GRID HELPERS =====
  const get3x3Background = (row, col) => {
    const blockRow = Math.floor(row / 3);
    const blockCol = Math.floor(col / 3);

    return (blockRow + blockCol) % 2 === 0
      ? "#EEF3FF"
      : "#FFFFFF";
  };

  const getCellHighlight = (row, col) => {
    if (selectedCell.row === row && selectedCell.col === col) return "#3377FF";

    // Highlight selected word
    if (selectedWord.number && selectedWord.direction) {
      const clue = [...clues.across, ...clues.down].find(c => 
        c.number === selectedWord.number && 
        (clues.across.includes(c) ? 'across' : 'down') === selectedWord.direction
      )
      
      if (clue) {
        if (selectedWord.direction === 'across') {
          if (row === clue.row && col >= clue.col && col < clue.col + clue.length) {
            return '#E3EDFF'
          }
        } else {
          if (col === clue.col && row >= clue.row && row < clue.row + clue.length) {
            return '#E3EDFF'
          }
        }
      }
    }
    
    return '#fff'
  };

  const handleCellClick = (row, col) => {
    setSelectedCell({ row, col });

    // Find all words that contain this cell
    const allClues = [...clues.across, ...clues.down]
    const wordsAtCell = []
    
    for (const clue of allClues) {
      const direction = clues.across.includes(clue) ? 'across' : 'down'
      if (direction === 'across') {
        if (row === clue.row && col >= clue.col && col < clue.col + clue.length) {
          wordsAtCell.push({ number: clue.number, direction: 'across' })
        }
      } else {
        if (col === clue.col && row >= clue.row && row < clue.row + clue.length) {
          wordsAtCell.push({ number: clue.number, direction: 'down' })
        }
      }
    }

    if (wordsAtCell.length === 0) return

    // If clicking on same cell with same word, cycle to next direction
    if (selectedCell.row === row && selectedCell.col === col && selectedWord.number) {
      const currentIndex = wordsAtCell.findIndex(w => w.number === selectedWord.number && w.direction === selectedWord.direction)
      if (currentIndex !== -1 && wordsAtCell.length > 1) {
        const nextWord = wordsAtCell[(currentIndex + 1) % wordsAtCell.length]
        setSelectedWord(nextWord)
        return
      }
    }

    // Otherwise select the first available word (prefer across if multiple)
    const acrossWord = wordsAtCell.find(w => w.direction === 'across')
    const downWord = wordsAtCell.find(w => w.direction === 'down')
    setSelectedWord(acrossWord || downWord)
  };

  const handleChange = (row, col, value) => {
    setAnswers(prev => ({
      ...prev,
      [`${row},${col}`]: value.toUpperCase()
    }));
  };

    const [selectedWord, setSelectedWord] = useState({ number: null, direction: null })
    const [completedWords, setCompletedWords] = useState([])
    const [score, setScore] = useState(0)
    const [timeRemaining, setTimeRemaining] = useState(1800)
    const [isPencilMode, setIsPencilMode] = useState(false)
    const [pencilMarks, setPencilMarks] = useState({})
    const [loading, setLoading] = useState(true)
    const [availableGrids, setAvailableGrids] = useState([])

  // Multiple crossword grids with 10+ words each
  const crosswordGrids = [
    {
      name: 'Technology Crossword',
      grid: {
        '0_0': { number: 1 }, '0_1': {}, '0_2': {}, '0_3': {}, '0_4': {}, '0_5': {}, '0_6': {}, '0_7': {}, '0_8': {},
        '1_0': {}, '1_1': { blocked: true }, '1_2': { number: 2 }, '1_3': {}, '1_4': {}, '1_5': {}, '1_6': { blocked: true }, '1_7': {}, '1_8': {},
        '2_0': { number: 3 }, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': { number: 4 },
        '3_0': {}, '3_1': { blocked: true }, '3_2': {}, '3_3': { blocked: true }, '3_4': {}, '3_5': { blocked: true }, '3_6': {}, '3_7': { blocked: true }, '3_8': {},
        '4_0': { number: 5 }, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': {},
        '5_0': {}, '5_1': { blocked: true }, '5_2': {}, '5_3': { blocked: true }, '5_4': {}, '5_5': { blocked: true }, '5_6': {}, '5_7': { blocked: true }, '5_8': {},
        '6_0': { number: 6 }, '6_1': {}, '6_2': {}, '6_3': {}, '6_4': {}, '6_5': {}, '6_6': {}, '6_7': {}, '6_8': {},
        '7_0': {}, '7_1': { blocked: true }, '7_2': { number: 7 }, '7_3': {}, '7_4': {}, '7_5': {}, '7_6': { blocked: true }, '7_7': {}, '7_8': {},
        '8_0': { number: 8 }, '8_1': {}, '8_2': {}, '8_3': { blocked: true }, '8_4': { number: 9 }, '8_5': {}, '8_6': {}, '8_7': {}, '8_8': { number: 10 }
      },
      clues: {
        across: [
          { number: 1, text: 'Programming language created by Guido van Rossum', answer: 'PYTHON', row: 0, col: 0, length: 6 },
          { number: 2, text: 'Markup language for web pages', answer: 'HTML', row: 1, col: 2, length: 4 },
          { number: 3, text: 'Version control system', answer: 'GIT', row: 2, col: 0, length: 3 },
          { number: 4, text: 'Mobile operating system by Google', answer: 'ANDROID', row: 2, col: 8, length: 1 },
          { number: 5, text: 'Database query language', answer: 'SQL', row: 4, col: 0, length: 3 },
          { number: 6, text: 'JavaScript runtime environment', answer: 'NODE', row: 6, col: 0, length: 4 },
          { number: 7, text: 'Cascading Style Sheets', answer: 'CSS', row: 7, col: 2, length: 3 },
          { number: 8, text: 'Application Programming Interface', answer: 'API', row: 8, col: 0, length: 3 },
          { number: 9, text: 'JavaScript framework by Facebook', answer: 'REACT', row: 8, col: 4, length: 4 },
          { number: 10, text: 'Artificial Intelligence', answer: 'AI', row: 8, col: 8, length: 1 }
        ],
        down: [
          { number: 1, text: 'Structured data format', answer: 'JSON', row: 0, col: 0, length: 4 },
          { number: 2, text: 'Hypertext Transfer Protocol', answer: 'HTTP', row: 1, col: 2, length: 4 },
          { number: 3, text: 'Cloud computing platform', answer: 'AWS', row: 2, col: 0, length: 3 },
          { number: 4, text: 'Relational database management', answer: 'MYSQL', row: 2, col: 8, length: 5 },
          { number: 5, text: 'Secure Shell protocol', answer: 'SSH', row: 4, col: 0, length: 3 }
        ]
      }
    },
    {
      name: 'General Knowledge',
      grid: {
        '0_0': { number: 1 }, '0_1': {}, '0_2': {}, '0_3': { blocked: true }, '0_4': { number: 2 }, '0_5': {}, '0_6': {}, '0_7': {}, '0_8': {},
        '1_0': {}, '1_1': { blocked: true }, '1_2': {}, '1_3': { blocked: true }, '1_4': {}, '1_5': { blocked: true }, '1_6': {}, '1_7': { blocked: true }, '1_8': {},
        '2_0': { number: 3 }, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': {},
        '3_0': {}, '3_1': { blocked: true }, '3_2': {}, '3_3': { blocked: true }, '3_4': {}, '3_5': { blocked: true }, '3_6': {}, '3_7': { blocked: true }, '3_8': {},
        '4_0': { number: 4 }, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': { number: 5 },
        '5_0': {}, '5_1': { blocked: true }, '5_2': {}, '5_3': { blocked: true }, '5_4': {}, '5_5': { blocked: true }, '5_6': {}, '5_7': { blocked: true }, '5_8': {},
        '6_0': { number: 6 }, '6_1': {}, '6_2': {}, '6_3': {}, '6_4': {}, '6_5': {}, '6_6': {}, '6_7': {}, '6_8': {},
        '7_0': {}, '7_1': { blocked: true }, '7_2': {}, '7_3': { blocked: true }, '7_4': {}, '7_5': { blocked: true }, '7_6': {}, '7_7': { blocked: true }, '7_8': {},
        '8_0': { number: 7 }, '8_1': {}, '8_2': {}, '8_3': { blocked: true }, '8_4': { number: 8 }, '8_5': {}, '8_6': {}, '8_7': {}, '8_8': { number: 9 }
      },
      clues: {
        across: [
          { number: 1, text: 'Largest mammal in the world', answer: 'WHALE', row: 0, col: 0, length: 5 },
          { number: 2, text: 'Capital of France', answer: 'PARIS', row: 0, col: 4, length: 5 },
          { number: 3, text: 'Red planet in our solar system', answer: 'MARS', row: 2, col: 0, length: 4 },
          { number: 4, text: 'Fastest land animal', answer: 'CHEETAH', row: 4, col: 0, length: 7 },
          { number: 5, text: 'Largest ocean on Earth', answer: 'PACIFIC', row: 4, col: 8, length: 1 },
          { number: 6, text: 'Currency of Japan', answer: 'YEN', row: 6, col: 0, length: 3 },
          { number: 7, text: 'Tallest mountain in the world', answer: 'EVEREST', row: 8, col: 0, length: 7 },
          { number: 8, text: 'Smallest country in the world', answer: 'VATICAN', row: 8, col: 4, length: 7 },
          { number: 9, text: 'Study of stars and planets', answer: 'ASTRONOMY', row: 8, col: 8, length: 1 }
        ],
        down: [
          { number: 1, text: 'Liquid essential for life', answer: 'WATER', row: 0, col: 0, length: 5 },
          { number: 2, text: 'Flying mammal', answer: 'BAT', row: 0, col: 4, length: 3 },
          { number: 3, text: 'Precious yellow metal', answer: 'GOLD', row: 2, col: 0, length: 4 },
          { number: 4, text: 'King of the jungle', answer: 'LION', row: 4, col: 0, length: 4 },
          { number: 5, text: 'Frozen water', answer: 'ICE', row: 4, col: 8, length: 3 }
        ]
      }
    },
    {
      name: 'Sports & Games',
      grid: {
        '0_0': { number: 1 }, '0_1': {}, '0_2': {}, '0_3': {}, '0_4': {}, '0_5': { blocked: true }, '0_6': { number: 2 }, '0_7': {}, '0_8': {},
        '1_0': {}, '1_1': { blocked: true }, '1_2': {}, '1_3': { blocked: true }, '1_4': {}, '1_5': { blocked: true }, '1_6': {}, '1_7': { blocked: true }, '1_8': {},
        '2_0': { number: 3 }, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': { number: 4 },
        '3_0': {}, '3_1': { blocked: true }, '3_2': {}, '3_3': { blocked: true }, '3_4': {}, '3_5': { blocked: true }, '3_6': {}, '3_7': { blocked: true }, '3_8': {},
        '4_0': { number: 5 }, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': {},
        '5_0': {}, '5_1': { blocked: true }, '5_2': {}, '5_3': { blocked: true }, '5_4': {}, '5_5': { blocked: true }, '5_6': {}, '5_7': { blocked: true }, '5_8': {},
        '6_0': { number: 6 }, '6_1': {}, '6_2': {}, '6_3': {}, '6_4': {}, '6_5': {}, '6_6': {}, '6_7': {}, '6_8': {},
        '7_0': {}, '7_1': { blocked: true }, '7_2': { number: 7 }, '7_3': {}, '7_4': {}, '7_5': {}, '7_6': { blocked: true }, '7_7': {}, '7_8': {},
        '8_0': { number: 8 }, '8_1': {}, '8_2': {}, '8_3': { blocked: true }, '8_4': { number: 9 }, '8_5': {}, '8_6': {}, '8_7': {}, '8_8': { number: 10 }
      },
      clues: {
        across: [
          { number: 1, text: 'Sport played with rackets and shuttlecock', answer: 'BADMINTON', row: 0, col: 0, length: 9 },
          { number: 2, text: 'Game played on ice with pucks', answer: 'HOCKEY', row: 0, col: 6, length: 3 },
          { number: 3, text: 'Sport with hoops and dribbling', answer: 'BASKETBALL', row: 2, col: 0, length: 10 },
          { number: 4, text: 'Water sport with boards', answer: 'SURFING', row: 2, col: 8, length: 1 },
          { number: 5, text: 'Combat sport with gloves', answer: 'BOXING', row: 4, col: 0, length: 6 },
          { number: 6, text: 'Japanese martial art', answer: 'KARATE', row: 6, col: 0, length: 6 },
          { number: 7, text: 'Sport with clubs and balls', answer: 'GOLF', row: 7, col: 2, length: 4 },
          { number: 8, text: 'Track and field event', answer: 'MARATHON', row: 8, col: 0, length: 8 },
          { number: 9, text: 'Winter sport on slopes', answer: 'SKIING', row: 8, col: 4, length: 6 },
          { number: 10, text: 'Racket sport on court', answer: 'TENNIS', row: 8, col: 8, length: 1 }
        ],
        down: [
          { number: 1, text: 'Team sport with oval ball', answer: 'RUGBY', row: 0, col: 0, length: 5 },
          { number: 2, text: 'Swimming stroke', answer: 'CRAWL', row: 0, col: 6, length: 5 },
          { number: 3, text: 'Cycling competition', answer: 'RACE', row: 2, col: 0, length: 4 },
          { number: 4, text: 'Archery target center', answer: 'BULLSEYE', row: 2, col: 8, length: 8 },
          { number: 5, text: 'Chess piece', answer: 'PAWN', row: 4, col: 0, length: 4 }
        ]
      }
    },
    {
      name: 'Science & Nature',
      grid: {
        '0_0': { number: 1 }, '0_1': {}, '0_2': {}, '0_3': {}, '0_4': { blocked: true }, '0_5': { number: 2 }, '0_6': {}, '0_7': {}, '0_8': {},
        '1_0': {}, '1_1': { blocked: true }, '1_2': {}, '1_3': {}, '1_4': { blocked: true }, '1_5': {}, '1_6': { blocked: true }, '1_7': {}, '1_8': {},
        '2_0': { number: 3 }, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': { number: 4 },
        '3_0': {}, '3_1': { blocked: true }, '3_2': {}, '3_3': { blocked: true }, '3_4': {}, '3_5': { blocked: true }, '3_6': {}, '3_7': { blocked: true }, '3_8': {},
        '4_0': { number: 5 }, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': {},
        '5_0': {}, '5_1': { blocked: true }, '5_2': {}, '5_3': { blocked: true }, '5_4': {}, '5_5': { blocked: true }, '5_6': {}, '5_7': { blocked: true }, '5_8': {},
        '6_0': { number: 6 }, '6_1': {}, '6_2': {}, '6_3': {}, '6_4': {}, '6_5': {}, '6_6': {}, '6_7': {}, '6_8': {},
        '7_0': {}, '7_1': { blocked: true }, '7_2': { number: 7 }, '7_3': {}, '7_4': {}, '7_5': {}, '7_6': { blocked: true }, '7_7': {}, '7_8': {},
        '8_0': { number: 8 }, '8_1': {}, '8_2': {}, '8_3': { blocked: true }, '8_4': { number: 9 }, '8_5': {}, '8_6': {}, '8_7': {}, '8_8': { number: 10 }
      },
      clues: {
        across: [
          { number: 1, text: 'Chemical element with symbol O', answer: 'OXYGEN', row: 0, col: 0, length: 6 },
          { number: 2, text: 'Study of living organisms', answer: 'BIOLOGY', row: 0, col: 5, length: 4 },
          { number: 3, text: 'Force that pulls objects down', answer: 'GRAVITY', row: 2, col: 0, length: 7 },
          { number: 4, text: 'Green pigment in plants', answer: 'CHLOROPHYLL', row: 2, col: 8, length: 1 },
          { number: 5, text: 'Unit of electric current', answer: 'AMPERE', row: 4, col: 0, length: 6 },
          { number: 6, text: 'Hardest natural substance', answer: 'DIAMOND', row: 6, col: 0, length: 7 },
          { number: 7, text: 'Speed of light constant', answer: 'VELOCITY', row: 7, col: 2, length: 8 },
          { number: 8, text: 'Basic unit of matter', answer: 'ATOM', row: 8, col: 0, length: 4 },
          { number: 9, text: 'Energy from the sun', answer: 'SOLAR', row: 8, col: 4, length: 5 },
          { number: 10, text: 'Deoxyribonucleic acid', answer: 'DNA', row: 8, col: 8, length: 1 }
        ],
        down: [
          { number: 1, text: 'Closest star to Earth', answer: 'SUN', row: 0, col: 0, length: 3 },
          { number: 2, text: 'Process plants use for food', answer: 'PHOTOSYNTHESIS', row: 0, col: 5, length: 14 },
          { number: 3, text: 'Colorless gas we breathe', answer: 'AIR', row: 2, col: 0, length: 3 },
          { number: 4, text: 'Smallest particle of element', answer: 'MOLECULE', row: 2, col: 8, length: 8 },
          { number: 5, text: 'Electric discharge in sky', answer: 'LIGHTNING', row: 4, col: 0, length: 9 }
        ]
      }
    },
    {
      name: 'Food & Cooking',
      grid: {
        '0_0': { number: 1 }, '0_1': {}, '0_2': {}, '0_3': {}, '0_4': { blocked: true }, '0_5': { number: 2 }, '0_6': {}, '0_7': {}, '0_8': {},
        '1_0': {}, '1_1': { blocked: true }, '1_2': {}, '1_3': {}, '1_4': { blocked: true }, '1_5': {}, '1_6': { blocked: true }, '1_7': {}, '1_8': {},
        '2_0': { number: 3 }, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': { number: 4 },
        '3_0': {}, '3_1': { blocked: true }, '3_2': {}, '3_3': { blocked: true }, '3_4': {}, '3_5': { blocked: true }, '3_6': {}, '3_7': { blocked: true }, '3_8': {},
        '4_0': { number: 5 }, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': {},
        '5_0': {}, '5_1': { blocked: true }, '5_2': {}, '5_3': { blocked: true }, '5_4': {}, '5_5': { blocked: true }, '5_6': {}, '5_7': { blocked: true }, '5_8': {},
        '6_0': { number: 6 }, '6_1': {}, '6_2': {}, '6_3': {}, '6_4': {}, '6_5': {}, '6_6': {}, '6_7': {}, '6_8': {},
        '7_0': {}, '7_1': { blocked: true }, '7_2': { number: 7 }, '7_3': {}, '7_4': {}, '7_5': {}, '7_6': { blocked: true }, '7_7': {}, '7_8': {},
        '8_0': { number: 8 }, '8_1': {}, '8_2': {}, '8_3': { blocked: true }, '8_4': { number: 9 }, '8_5': {}, '8_6': {}, '8_7': {}, '8_8': { number: 10 }
      },
      clues: {
        across: [
          { number: 1, text: 'Italian dish with noodles', answer: 'PASTA', row: 0, col: 0, length: 5 },
          { number: 2, text: 'Japanese raw fish dish', answer: 'SUSHI', row: 0, col: 5, length: 4 },
          { number: 3, text: 'Mexican flatbread', answer: 'TORTILLA', row: 2, col: 0, length: 8 },
          { number: 4, text: 'French pastry', answer: 'CROISSANT', row: 2, col: 8, length: 1 },
          { number: 5, text: 'Cooking method with oil', answer: 'FRYING', row: 4, col: 0, length: 6 },
          { number: 6, text: 'Sweet dessert with layers', answer: 'CAKE', row: 6, col: 0, length: 4 },
          { number: 7, text: 'Hot beverage from beans', answer: 'COFFEE', row: 7, col: 2, length: 6 },
          { number: 8, text: 'Breakfast grain dish', answer: 'CEREAL', row: 8, col: 0, length: 6 },
          { number: 9, text: 'Frozen dessert', answer: 'ICECREAM', row: 8, col: 4, length: 8 },
          { number: 10, text: 'Citrus fruit', answer: 'ORANGE', row: 8, col: 8, length: 1 }
        ],
        down: [
          { number: 1, text: 'White cooking ingredient', answer: 'SALT', row: 0, col: 0, length: 4 },
          { number: 2, text: 'Cooking utensil for flipping', answer: 'SPATULA', row: 0, col: 5, length: 7 },
          { number: 3, text: 'Herb used in cooking', answer: 'THYME', row: 2, col: 0, length: 5 },
          { number: 4, text: 'Kitchen appliance for baking', answer: 'OVEN', row: 2, col: 8, length: 4 },
          { number: 5, text: 'Dairy product', answer: 'CHEESE', row: 4, col: 0, length: 6 }
        ]
      }
    }
  ]

  useEffect(() => {
    fetchGridsFromDatabase()
  }, [])

  useEffect(() => {
    if (availableGrids.length > 0) {
      loadNewGame()
    }
  }, [currentGrid, availableGrids])

  const fetchGridsFromDatabase = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/crossword/grids')
      const data = await response.json()
      setAvailableGrids(data.grids || [])
    } catch (error) {
      console.error('Failed to fetch grids:', error)
      setAvailableGrids(crosswordGrids)
    }
  }

  useEffect(() => {
    if (timeRemaining > 0) {
      const timer = setTimeout(() => setTimeRemaining(timeRemaining - 1), 1000)
      return () => clearTimeout(timer)
    }
  }, [timeRemaining])

  const loadNewGame = () => {
    if (availableGrids.length === 0) return
    
    const gameData = availableGrids[currentGrid % availableGrids.length]
    // Normalize grid data: backend may return grid_data as a JSON string or as
    // an object with `size` and `black_boxes`. Local fallback grids use a
    // mapping keyed by `row_col`.
    let raw = gameData.grid_data ?? gameData.grid
    let parsed = raw
    try {
      if (typeof parsed === 'string') parsed = JSON.parse(parsed)
    } catch (e) {
      // ignore parse errors and fall back to other formats
      parsed = raw
    }

    let dataMap = {}

    if (parsed && parsed.size && Array.isArray(parsed.black_boxes)) {
      const size = parsed.size
      // initialize empty cells
      for (let r = 0; r < size; r++) {
        for (let c = 0; c < size; c++) {
          dataMap[`${r}_${c}`] = {}
        }
      }
      // mark black boxes
      for (const idx of parsed.black_boxes) {
        const r = Math.floor(idx / size)
        const c = idx % size
        dataMap[`${r}_${c}`].blocked = true
      }
      // add clue numbers from clues if available
      if (gameData.clues) {
        ;[...gameData.clues.across, ...gameData.clues.down].forEach(clue => {
          const key = `${clue.row}_${clue.col}`
          dataMap[key] = dataMap[key] || {}
          dataMap[key].number = clue.number
        })
      }
    } else if (parsed && typeof parsed === 'object') {
      // assume it's already a row_col map
      dataMap = parsed
    } else if (gameData.grid) {
      dataMap = gameData.grid
    } else {
      dataMap = {}
    }

    setGrid({ name: gameData.name, data: dataMap })
    setClues(gameData.clues)
    
    // Store correct answers
    const correctAns = {}
    gameData.clues.across.forEach(clue => {
      correctAns[`${clue.number}_across`] = clue.answer
    })
    gameData.clues.down.forEach(clue => {
      correctAns[`${clue.number}_down`] = clue.answer
    })
    setCorrectAnswers(correctAns)
    
    // Reset game state
    setAnswers({})
    setPencilMarks({})
    setCompletedWords([])
    setScore(0)
    setTimeRemaining(1800)
    setSelectedCell({ row: null, col: null })
    setSelectedWord({ number: null, direction: null })
    setLoading(false)
  }


  const handleCellInput = (row, col, value) => {
    // Only allow single character
    if (value.length > 1) {
      value = value.slice(-1)
    }

    const key = `${row},${col}`
    
    if (value) {
      // User entered a character
      if (isPencilMode) {
        setPencilMarks(prev => ({ ...prev, [key]: value.toUpperCase() }))
      } else {
        setAnswers(prev => ({ ...prev, [key]: value.toUpperCase() }))
        setPencilMarks(prev => ({ ...prev, [key]: '' })) // Clear pencil mark
      }

      // Auto-move to next cell
      moveToNextCell(row, col)
    } else {
      // User cleared the cell
      if (isPencilMode) {
        setPencilMarks(prev => ({ ...prev, [key]: '' }))
      } else {
        setAnswers(prev => ({ ...prev, [key]: '' }))
      }
    }
  }

  const handleCellKeyDown = (row, col, e) => {
    // Handle arrow keys for navigation
    if (e.key === 'ArrowRight') {
      e.preventDefault()
      const nextCol = col + 1
      if (nextCol < 9) {
        const nextCell = grid?.data?.[`${row}_${nextCol}`]
        if (nextCell && !nextCell.blocked) {
          setSelectedCell({ row, col: nextCol })
          setTimeout(() => {
            const nextInput = document.querySelector(`input[data-cellkey="${row}_${nextCol}"]`)
            if (nextInput) {
              nextInput.focus()
              nextInput.select()
            }
          }, 0)
          // Set to across direction
          if (selectedWord.direction !== 'across') {
            const allClues = [...clues.across, ...clues.down]
            for (const clue of allClues) {
              const direction = clues.across.includes(clue) ? 'across' : 'down'
              if (direction === 'across' && row === clue.row && nextCol >= clue.col && nextCol < clue.col + clue.length) {
                setSelectedWord({ number: clue.number, direction: 'across' })
                break
              }
            }
          }
        }
      }
      return
    }

    if (e.key === 'ArrowLeft') {
      e.preventDefault()
      const prevCol = col - 1
      if (prevCol >= 0) {
        const prevCell = grid?.data?.[`${row}_${prevCol}`]
        if (prevCell && !prevCell.blocked) {
          setSelectedCell({ row, col: prevCol })
          setTimeout(() => {
            const prevInput = document.querySelector(`input[data-cellkey="${row}_${prevCol}"]`)
            if (prevInput) {
              prevInput.focus()
              prevInput.select()
            }
          }, 0)
          // Set to across direction
          if (selectedWord.direction !== 'across') {
            const allClues = [...clues.across, ...clues.down]
            for (const clue of allClues) {
              const direction = clues.across.includes(clue) ? 'across' : 'down'
              if (direction === 'across' && row === clue.row && prevCol >= clue.col && prevCol < clue.col + clue.length) {
                setSelectedWord({ number: clue.number, direction: 'across' })
                break
              }
            }
          }
        }
      }
      return
    }

    if (e.key === 'ArrowDown') {
      e.preventDefault()
      const nextRow = row + 1
      if (nextRow < 9) {
        const nextCell = grid?.data?.[`${nextRow}_${col}`]
        if (nextCell && !nextCell.blocked) {
          setSelectedCell({ row: nextRow, col })
          setTimeout(() => {
            const nextInput = document.querySelector(`input[data-cellkey="${nextRow}_${col}"]`)
            if (nextInput) {
              nextInput.focus()
              nextInput.select()
            }
          }, 0)
          // Set to down direction
          if (selectedWord.direction !== 'down') {
            const allClues = [...clues.across, ...clues.down]
            for (const clue of allClues) {
              const direction = clues.across.includes(clue) ? 'across' : 'down'
              if (direction === 'down' && col === clue.col && nextRow >= clue.row && nextRow < clue.row + clue.length) {
                setSelectedWord({ number: clue.number, direction: 'down' })
                break
              }
            }
          }
        }
      }
      return
    }

    if (e.key === 'ArrowUp') {
      e.preventDefault()
      const prevRow = row - 1
      if (prevRow >= 0) {
        const prevCell = grid?.data?.[`${prevRow}_${col}`]
        if (prevCell && !prevCell.blocked) {
          setSelectedCell({ row: prevRow, col })
          setTimeout(() => {
            const prevInput = document.querySelector(`input[data-cellkey="${prevRow}_${col}"]`)
            if (prevInput) {
              prevInput.focus()
              prevInput.select()
            }
          }, 0)
          // Set to down direction
          if (selectedWord.direction !== 'down') {
            const allClues = [...clues.across, ...clues.down]
            for (const clue of allClues) {
              const direction = clues.across.includes(clue) ? 'across' : 'down'
              if (direction === 'down' && col === clue.col && prevRow >= clue.row && prevRow < clue.row + clue.length) {
                setSelectedWord({ number: clue.number, direction: 'down' })
                break
              }
            }
          }
        }
      }
      return
    }

    // Handle backspace/delete to move to previous cell
    if ((e.key === 'Backspace' || e.key === 'Delete') && !answers[`${row},${col}`] && !pencilMarks[`${row},${col}`]) {
      // Only move back if current cell is empty
      e.preventDefault()
      moveToPreviousCell(row, col)
    }
  }

  const moveToNextCell = (row, col) => {
    if (!selectedWord.number || !selectedWord.direction) return

    const direction = selectedWord.direction
    let nextRow = row
    let nextCol = col

    // Move to next cell based on direction
    if (direction === 'across') {
      nextCol = col + 1
    } else {
      nextRow = row + 1
    }

    // Check bounds
    if (nextRow >= 9 || nextCol >= 9) return

    // Check if next cell is blocked
    const nextCell = grid?.data?.[`${nextRow}_${nextCol}`]
    if (!nextCell || nextCell.blocked) return

    // Check if next cell is still part of the same word
    const clue = clues[direction].find(c => 
      c.number === selectedWord.number
    )

    if (!clue) return

    if (direction === 'across') {
      // Check if next cell is within word bounds (across)
      if (nextRow === clue.row && nextCol >= clue.col && nextCol < clue.col + clue.length) {
        setSelectedCell({ row: nextRow, col: nextCol })
        // Focus the next input element
        setTimeout(() => {
          const nextInput = document.querySelector(`input[data-cellkey="${nextRow}_${nextCol}"]`)
          if (nextInput) {
            nextInput.focus()
            nextInput.select()
          }
        }, 0)
      }
    } else {
      // Check if next cell is within word bounds (down)
      if (nextCol === clue.col && nextRow >= clue.row && nextRow < clue.row + clue.length) {
        setSelectedCell({ row: nextRow, col: nextCol })
        // Focus the next input element
        setTimeout(() => {
          const nextInput = document.querySelector(`input[data-cellkey="${nextRow}_${nextCol}"]`)
          if (nextInput) {
            nextInput.focus()
            nextInput.select()
          }
        }, 0)
      }
    }
  }

  const moveToPreviousCell = (row, col) => {
    if (!selectedWord.number || !selectedWord.direction) return

    const direction = selectedWord.direction
    let prevRow = row
    let prevCol = col

    // Move to previous cell based on direction
    if (direction === 'across') {
      prevCol = col - 1
    } else {
      prevRow = row - 1
    }

    // Check bounds
    if (prevRow < 0 || prevCol < 0) return

    // Check if previous cell is blocked
    const prevCell = grid?.data?.[`${prevRow}_${prevCol}`]
    if (!prevCell || prevCell.blocked) return

    // Check if previous cell is still part of the same word
    const clue = clues[direction].find(c => 
      c.number === selectedWord.number
    )

    if (!clue) return

    if (direction === 'across') {
      // Check if previous cell is within word bounds (across)
      if (prevRow === clue.row && prevCol >= clue.col && prevCol < clue.col + clue.length) {
        setSelectedCell({ row: prevRow, col: prevCol })
        // Focus the previous input element
        setTimeout(() => {
          const prevInput = document.querySelector(`input[data-cellkey="${prevRow}_${prevCol}"]`)
          if (prevInput) {
            prevInput.focus()
            prevInput.select()
          }
        }, 0)
      }
    } else {
      // Check if previous cell is within word bounds (down)
      if (prevCol === clue.col && prevRow >= clue.row && prevRow < clue.row + clue.length) {
        setSelectedCell({ row: prevRow, col: prevCol })
        // Focus the previous input element
        setTimeout(() => {
          const prevInput = document.querySelector(`input[data-cellkey="${prevRow}_${prevCol}"]`)
          if (prevInput) {
            prevInput.focus()
            prevInput.select()
          }
        }, 0)
      }
    }
  }

  const handlePencilModeToggle = () => {
    // If turning OFF pencil mode, promote all pencil marks to answers
    if (isPencilMode) {
      const newAnswers = { ...answers }
      Object.keys(pencilMarks).forEach(cellKey => {
        if (pencilMarks[cellKey] && !answers[cellKey]) {
          // Only promote if there's no confirmed answer yet
          newAnswers[cellKey] = pencilMarks[cellKey]
        }
      })
      setAnswers(newAnswers)
      // Clear pencil marks after promoting
      setPencilMarks({})
    }
    setIsPencilMode(!isPencilMode)
  }

  const checkWord = () => {
    if (!selectedWord.number || !selectedWord.direction) {
      showPopup('Please select a word first!', 'info')
      return
    }
    
    const wordKey = `${selectedWord.number}_${selectedWord.direction}`
    const correctAnswer = correctAnswers[wordKey]
    
    if (!correctAnswer) return
    
    // Get user's answer for this word
    const clue = [...clues.across, ...clues.down].find(c => 
      c.number === selectedWord.number && 
      (clues.across.includes(c) ? 'across' : 'down') === selectedWord.direction
    )
    
    if (!clue) return
    
    let userAnswer = ''
    for (let i = 0; i < clue.length; i++) {
      const cellKey = selectedWord.direction === 'across' 
        ? `${clue.row},${clue.col + i}`
        : `${clue.row + i},${clue.col}`
      userAnswer += answers[cellKey] || ''
    }

    // Check if user has entered any confirmed answer (not just pencil marks)
    if (!userAnswer || userAnswer.length === 0) {
      showPopup('Please enter the answer first (not just pencil marks)!', 'info')
      return
    }
    
    if (userAnswer === correctAnswer) {
      if (!completedWords.includes(wordKey)) {
        setCompletedWords(prev => [...prev, wordKey])
        setScore(prev => prev + 1)
        showPopup(`Correct! "${correctAnswer}" +1 point. Total: ${score + 1}`, 'success')
      } else {
        showPopup('Word already completed!', 'info')
      }
    } else {
      showPopup(`Incorrect. The answer is "${correctAnswer}"`, 'error')
    }
  }

  const completeGame = () => {
    const completionTime = 1800 - timeRemaining
    const totalWords = clues.across.length + clues.down.length
    
    // Only give time bonus if player completed at least 50% of words
    const completionPercentage = (score / totalWords) * 100
    const timeBonus = completionPercentage >= 50 ? timeRemaining * 0.1 : 0
    
    // Minimum time requirement: must play for at least 2 minutes to get time bonus
    const minimumPlayTime = 120 // 2 minutes
    const actualTimeBonus = completionTime >= minimumPlayTime ? timeBonus : 0
    
    const finalScore = score + actualTimeBonus
    
    // Save game result
    const gameResult = {
      rank: 1,
      team_no: user?.team_no || 18,
      player_name: member?.name || 'Player',
      final_score: finalScore,
      words_completed: score,
      total_words: totalWords,
      completion_time: completionTime,
      created_at: new Date().toISOString(),
      grid_name: grid.name
    }
    
    const existingResults = JSON.parse(localStorage.getItem('gameResults') || '[]')
    existingResults.push(gameResult)
    existingResults.sort((a, b) => b.final_score - a.final_score)
    existingResults.forEach((result, index) => {
      result.rank = index + 1
    })
    localStorage.setItem('gameResults', JSON.stringify(existingResults))
    
    navigate('/results', {
      state: {
        score: score,
        timeBonus: actualTimeBonus,
        finalScore: finalScore,
        wordsCompleted: score,
        totalWords: totalWords,
        completionTime: completionTime,
        gridName: grid.name,
        completionPercentage: completionPercentage.toFixed(1)
      }
    })
  }

  const startNewGame = () => {
    setCurrentGrid((currentGrid + 1) % availableGrids.length)
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  const handleLogout = async () => {
    await signOut()
    navigate('/login')
  }

  const isWordCompleted = (number, direction) => {
    return completedWords.includes(`${number}_${direction}`)
  }

  if (loading) {
    return <div style={{ padding: '40px', textAlign: 'center', fontFamily: 'Inter, sans-serif' }}>Loading crossword...</div>
  }

  return (
    <>
      <PopupMessage show={popup.show} type={popup.type} message={popup.message} onClose={closePopup} />
    <div style={{ padding: '24px', fontFamily: 'Inter, sans-serif', width: '100%', height: '100vh', display: 'flex', flexDirection: 'column', backgroundColor: 'var(--bg-primary)', transition: 'background-color 0.3s ease', overflow: 'hidden' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px', backgroundColor: 'var(--card-bg)', padding: '16px 24px', borderRadius: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)', flexShrink: 0 }}>
        <div>
          <h1 style={{ margin: 0, color: '#3377FF', fontSize: '28px', fontWeight: 'bold' }}>🧩 {grid.name}</h1>
          <div style={{ marginTop: '8px', display: 'flex', gap: '24px' }}>
            <span style={{ color: 'var(--text-primary)', fontSize: '16px' }}>Score: <strong>{score}</strong></span>
            <span style={{ color: 'var(--text-primary)', fontSize: '16px' }}>Words: <strong>{completedWords.length}/{clues.across.length + clues.down.length}</strong></span>
            <span style={{ color: timeRemaining < 300 ? '#FF3B3B' : '#06C270', fontSize: '16px', fontWeight: 'bold' }}>⏱️ {formatTime(timeRemaining)}</span>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <ThemeToggle />
          <span style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>Team {user?.team_no} - {member?.name}</span>
          <button onClick={handleLogout} style={{ padding: '8px 16px', backgroundColor: '#FF3B3B', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer', fontSize: '14px' }}>Logout</button>
        </div>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: '24px', width: '100%', flex: 1, overflow: 'hidden' }}>
        <div style={{ backgroundColor: 'var(--card-bg)', padding: '20px', borderRadius: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)', transition: 'all 0.3s ease', display: 'flex', flexDirection: 'column', overflow: 'hidden', border: '1px solid #E0E0E0' }}>
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(9, 45px)', 
            gridTemplateRows: 'repeat(9, 45px)', 
            gap: '1px',
            border: '2px solid #3A3A3C',
            padding: '12px',
            backgroundColor: '#3A3A3C',
            borderRadius: '8px',
            margin: '0 auto',
            width: 'fit-content',
            flexShrink: 0
          }}>
            {Array.from({ length: 81 }, (_, i) => {
              const row = Math.floor(i / 9)
              const col = i % 9
              const cellKey = `${row}_${col}`
              const answerKey = `${row},${col}`
              const cell = grid.data[cellKey] || {}
              const cellValue = answers[answerKey] || ''
              const pencilValue = pencilMarks[answerKey] || ''
              const highlight = highlightedCells[answerKey]
              const highlightStyle = highlight === 'correct'
                ? { boxShadow: 'inset 0 0 0 3px #06C270' }
                : highlight === 'incorrect'
                ? { boxShadow: 'inset 0 0 0 3px #FF3B3B' }
                : {}
              
              return (
                <div
                  key={i}
                  style={{
                    width: '45px',
                    height: '45px',
                    backgroundColor: cell.blocked? '#000': getCellHighlight(row, col),
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '17px',
                    fontWeight: 'bold',
                    position: 'relative',
                    cursor: cell.blocked ? 'default' : 'pointer',
                    color: selectedCell.row === row && selectedCell.col === col ? 'white' : 'var(--text-primary)',
                    border: '1px solid var(--border-color)',
                    ...highlightStyle
                  }}
                  onClick={() => !cell.blocked && handleCellClick(row, col)}
                >
                  {cell.number && (
                    <span style={{ 
                      position: 'absolute', 
                      top: '2px', 
                      left: '3px', 
                      fontSize: '12px',
                      color: '#3377FF',
                      fontWeight: 'bold'
                    }}>
                      {cell.number}
                    </span>
                  )}
                  {!cell.blocked && (
                    <input
                      type="text"
                      maxLength="1"
                      value={cellValue}
                      onChange={(e) => handleCellInput(row, col, e.target.value)}
                      onKeyDown={(e) => handleCellKeyDown(row, col, e)}
                      data-cellkey={cellKey}
                      style={{
                        width: '100%',
                        height: '100%',
                        border: 'none',
                        background: 'transparent',
                        textAlign: 'center',
                        fontSize: '17px',
                        fontWeight: 'bold',
                        color: 'inherit',
                        outline: 'none',
                        padding: '0',
                        margin: '0',
                        boxSizing: 'border-box',
                        lineHeight: '45px',
                        fontFamily: 'inherit',
                        letterSpacing: '0',
                        textTransform: 'uppercase'
                      }}
                      onFocus={() => handleCellClick(row, col)}
                    />
                  )}
                  {!cell.blocked && pencilValue && !cellValue && (
                    <span style={{
                      position: 'absolute',
                      bottom: '2px',
                      right: '3px',
                      fontSize: '10px',
                      color: '#8F90A6',
                      fontStyle: 'italic'
                    }}>
                      {pencilValue}
                    </span>
                  )}
                </div>
              )
            })}
          </div>
          
          <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'center', gap: '14px', flexWrap: 'wrap', flexShrink: 0 }}>
            <button 
              onClick={handlePencilModeToggle}
              style={{ 
                padding: '11px 20px', 
                backgroundColor: isPencilMode ? 'var(--btn-primary-bg)' : 'var(--btn-secondary-bg)', 
                color: isPencilMode ? 'var(--btn-primary-text)' : 'var(--btn-secondary-text)', 
                border: 'none', 
                borderRadius: '6px', 
                cursor: 'pointer', 
                fontSize: '14px',
                fontWeight: '600',
                transition: 'all 0.2s ease'
              }}
            >
              ✏️ Pencil {isPencilMode ? 'ON' : 'OFF'}
            </button>
            <button 
              onClick={checkWord}
              style={{ 
                padding: '11px 20px', 
                backgroundColor: '#06C270', 
                color: 'white', 
                border: 'none', 
                borderRadius: '6px', 
                cursor: 'pointer', 
                fontSize: '14px',
                fontWeight: '600'
              }}
            >
              ✓ Check Word
            </button>
            <button 
              onClick={startNewGame}
              style={{ 
                padding: '11px 20px', 
                backgroundColor: '#FFCC00', 
                color: '#3A3A3C', 
                border: 'none', 
                borderRadius: '6px', 
                cursor: 'pointer', 
                fontSize: '14px',
                fontWeight: '600'
              }}
            >
              🎲 New Grid
            </button>
            <button 
              onClick={completeGame}
              style={{ 
                padding: '11px 20px', 
                backgroundColor: '#FF9800', 
                color: 'white', 
                border: 'none', 
                borderRadius: '6px', 
                cursor: 'pointer', 
                fontSize: '14px',
                fontWeight: '600'
              }}
            >
              🏁 Complete Game
            </button>
          </div>
        </div>

        <div style={{ backgroundColor: 'var(--card-bg)', padding: '16px', borderRadius: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)', overflow: 'visible', maxHeight: '100%', width: 'auto', minWidth: '300px', border: '1px solid var(--border-color)' }}>
          <h3 style={{ color: '#3377FF', borderBottom: '2px solid #3377FF', paddingBottom: '8px', fontSize: '17px', fontWeight: 'bold', marginTop: 0, marginBottom: '10px' }}>Across</h3>
          <div style={{ marginBottom: '10px' }}>
            {clues.across.map(clue => (
              <div 
                key={`across-${clue.number}`}
                onClick={() => setSelectedWord({ number: clue.number, direction: 'across' })}
                style={{ 
                  padding: '8px', 
                  cursor: 'pointer', 
                  borderRadius: '6px', 
                  marginBottom: '4px',
                  backgroundColor: selectedWord.number === clue.number && selectedWord.direction === 'across' ? '#E3EDFF' : 'transparent',
                  border: isWordCompleted(clue.number, 'across') ? '2px solid #06C270' : '1px solid transparent'
                }} 
                onMouseOver={(e) => e.target.style.backgroundColor = '#F2F2F5'} 
                onMouseOut={(e) => e.target.style.backgroundColor = selectedWord.number === clue.number && selectedWord.direction === 'across' ? '#E3EDFF' : 'transparent'}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
                  <strong style={{ color: selectedWord.number === clue.number && selectedWord.direction === 'across' ? '#2659BF' : '#3377FF', fontSize: '13px', minWidth: '24px' }}>{clue.number}.</strong>
                  <span style={{ fontSize: '13px', lineHeight: '1.4', color: selectedWord.number === clue.number && selectedWord.direction === 'across' ? '#2659BF' : 'var(--text-primary)' }}>{clue.text} ({clue.length} letters)</span>
                  {isWordCompleted(clue.number, 'across') && <span style={{ color: '#06C270', fontSize: '15px' }}>✓</span>}
                </div>
              </div>
            ))}
          </div>
          
          <h3 style={{ color: '#3377FF', borderBottom: '2px solid #3377FF', paddingBottom: '8px', fontSize: '17px', fontWeight: 'bold', marginBottom: '10px', marginTop: '10px' }}>Down</h3>
          <div>
            {clues.down.map(clue => (
              <div 
                key={`down-${clue.number}`}
                onClick={() => setSelectedWord({ number: clue.number, direction: 'down' })}
                style={{ 
                  padding: '8px', 
                  cursor: 'pointer', 
                  borderRadius: '6px', 
                  marginBottom: '4px',
                  backgroundColor: selectedWord.number === clue.number && selectedWord.direction === 'down' ? '#E3EDFF' : 'transparent',
                  border: isWordCompleted(clue.number, 'down') ? '2px solid #06C270' : '1px solid transparent'
                }} 
                onMouseOver={(e) => e.target.style.backgroundColor = '#F2F2F5'} 
                onMouseOut={(e) => e.target.style.backgroundColor = selectedWord.number === clue.number && selectedWord.direction === 'down' ? '#E3EDFF' : 'transparent'}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
                  <strong style={{ color: selectedWord.number === clue.number && selectedWord.direction === 'down' ? '#2659BF' : '#3377FF', fontSize: '13px', minWidth: '24px' }}>{clue.number}.</strong>
                  <span style={{ fontSize: '13px', lineHeight: '1.4', color: selectedWord.number === clue.number && selectedWord.direction === 'down' ? '#2659BF' : 'var(--text-primary)' }}>{clue.text} ({clue.length} letters)</span>
                  {isWordCompleted(clue.number, 'down') && <span style={{ color: '#06C270', fontSize: '15px' }}>✓</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
    </>
  )
}

export default SimpleCrosswordGame