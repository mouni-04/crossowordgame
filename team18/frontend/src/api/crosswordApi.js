import { httpJson } from './http.js'
import { getAuthToken } from '../auth/tokenStorage.js'

export const crosswordApi = {
  // Get available grids
  async getGrids() {
    const token = getAuthToken()
    const response = await httpJson('/api/crossword/grids', { method: 'GET', token })
    return response.grids || []
  },

  // Start a new game - call backend
  async startGame(gridId = null, timeLimit = 1800) {
    try {
      let targetGridId = gridId
      
      // If no gridId, get random grid from available grids
      if (!targetGridId) {
        const grids = await this.getGrids()
        if (!grids || grids.length === 0) {
          throw new Error('No grids available')
        }
        targetGridId = grids[Math.floor(Math.random() * grids.length)].id
      }
      
      const token = getAuthToken()
      const response = await httpJson('/api/crossword/start', {
        method: 'POST',
        token,
        body: {
          grid_id: targetGridId,
          time_limit: timeLimit
        }
      })
      
      
      return {
        session_id: response.session_id,
        grid: response.grid,
        clues: response.clues,
        time_limit: response.time_limit,
        start_time: response.start_time,
        current_answers: {},
        pencil_marks: {},
        completed_words: [],
        score: 0
      }
    } catch (error) {
      console.error('Error starting game:', error)
      throw error
    }
  },

  // Get current game state
  async getGameState(sessionId) {
    try {
      const token = getAuthToken()
      const response = await httpJson(`/api/crossword/state?session_id=${sessionId}`, { method: 'GET', token })
      return response
    } catch (error) {
      console.error('Error getting game state:', error)
      throw error
    }
  },

  // Update game - record cell entry
  async updateCell(sessionId, row, col, letter, isPencil = false) {
    try {
      const token = getAuthToken()
      const response = await httpJson('/api/crossword/update', {
        method: 'POST',
        token,
        body: {
          session_id: sessionId,
          row,
          col,
          letter,
          is_pencil: isPencil
        }
      })
      return response
    } catch (error) {
      console.error('Error updating cell:', error)
      throw error
    }
  },

  // Validate a word
  async validateWord(sessionId, number, direction) {
    try {
      const token = getAuthToken()
      const response = await httpJson('/api/crossword/validate', {
        method: 'POST',
        token,
        body: {
          session_id: sessionId,
          number,
          direction
        }
      })
      return response
    } catch (error) {
      console.error('Error validating word:', error)
      throw error
    }
  },

  // Complete game and get final score
  async completeGame(sessionId) {
    try {
      const token = getAuthToken()
      const response = await httpJson('/api/crossword/complete', {
        method: 'POST',
        token,
        body: {
          session_id: sessionId
        }
      })
      return response
    } catch (error) {
      console.error('Error completing game:', error)
      throw error
    }
  },

  // Get leaderboard with filtering options
  async getLeaderboard(limit = 100, filter = 'best') {
    try {
      const token = getAuthToken()
      const response = await httpJson(
        `/api/crossword/leaderboard?limit=${limit}&filter=${filter}`,
        { method: 'GET', token }
      )
      return response.leaderboard || []
    } catch (error) {
      console.error('Error getting leaderboard:', error)
      return []
    }
  },

  // Get all scores (every attempt)
  async getAllLeaderboard(limit = 100) {
    return this.getLeaderboard(limit, 'all')
  },

  // Get latest scores per player
  async getLatestLeaderboard(limit = 100) {
    return this.getLeaderboard(limit, 'latest')
  },

  // Get best scores per player
  async getBestLeaderboard(limit = 100) {
    return this.getLeaderboard(limit, 'best')
  },

  // Get player statistics
  async getPlayerStats(playerId) {
    try {
      const token = getAuthToken()
      const response = await httpJson(
        `/api/crossword/player-stats/${playerId}`,
        { method: 'GET', token }
      )
      return response
    } catch (error) {
      console.error('Error getting player stats:', error)
      return null
    }
  },

  // Share game results (returns shareable URL/image pattern)
  async shareGame(sessionId) {
    try {
      // For now, return a message - backend can implement image generation
      return {
        session_id: sessionId,
        share_url: `${window.location.origin}?share=${sessionId}`,
        message: 'Game result shared!'
      }
    } catch (error) {
      console.error('Error sharing game:', error)
      throw error
    }
  }
}