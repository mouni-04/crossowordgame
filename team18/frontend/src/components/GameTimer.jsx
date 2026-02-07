import { useState, useEffect } from 'react'

function GameTimer({ timeRemaining }) {
  const [displayTime, setDisplayTime] = useState(timeRemaining)

  useEffect(() => {
    setDisplayTime(timeRemaining)
  }, [timeRemaining])

  useEffect(() => {
    if (displayTime <= 0) return

    const timer = setInterval(() => {
      setDisplayTime(prev => Math.max(0, prev - 1))
    }, 1000)

    return () => clearInterval(timer)
  }, [displayTime])

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  const getTimerClass = () => {
    if (displayTime <= 0) return 'timer expired'
    if (displayTime <= 60) return 'timer warning'
    if (displayTime <= 300) return 'timer caution'
    return 'timer normal'
  }

  return (
    <div className={getTimerClass()}>
      <span className="timer-icon">⏱️</span>
      <span className="timer-display">{formatTime(displayTime)}</span>
      {displayTime <= 0 && <span className="timer-status">Time's Up!</span>}
    </div>
  )
}

export default GameTimer