# Backend Game API Documentation

## Overview
The Crossword Game backend provides a complete REST API for managing crossword game sessions, scoring, and leaderboards. All endpoints (except grids) require Bearer token authentication.

## Authentication

### Login Endpoint
**POST** `/api/login`

Request body:
```json
{
  "username": "string (email or username)",
  "password": "string"
}
```

Response:
```json
{
  "token": "string (Bearer token)",
  "expires_at": "ISO8601 timestamp",
  "user": {
    "id": 1,
    "username": "Team 18",
    "team_no": 18
  },
  "member": {
    "id": 1,
    "name": "Member Name",
    "email": "member@example.com",
    "phone": "phone number"
  }
}
```

### Get Current User
**GET** `/api/me`

Headers:
```
Authorization: Bearer {token}
```

Response:
```json
{
  "user": {
    "id": 1,
    "username": "Team 18",
    "team_no": 18
  },
  "member": {
    "id": 1,
    "name": "Member Name",
    "email": "member@example.com",
    "phone": "phone number"
  }
}
```

## Game APIs

### Get Available Grids
**GET** `/api/crossword/grids`

Response:
```json
{
  "grids": [
    {
      "id": 101,
      "name": "Grid Name",
      "grid_data": {
        "size": 9,
        "black_boxes": [0, 1, 2, 10, 20, ...]
      },
      "clues": {
        "across": [
          {
            "number": 1,
            "text": "Clue text",
            "length": 5,
            "row": 0,
            "col": 0,
            "answer": "HELLO"
          }
        ],
        "down": [...]
      }
    }
  ]
}
```

### Start Game
**POST** `/api/crossword/start`

Headers:
```
Authorization: Bearer {token}
Content-Type: application/json
```

Request body:
```json
{
  "grid_id": 101,
  "time_limit": 1800
}
```

Response:
```json
{
  "session_id": 42,
  "grid": {
    "id": 101,
    "name": "Grid Name",
    "size": 9,
    "black_boxes": [0, 1, 2, ...],
    "clues": {
      "across": [...],
      "down": [...]
    }
  },
  "time_limit": 1800,
  "start_time": "2024-01-15T10:00:00Z"
}
```

### Update Cell
**POST** `/api/crossword/update`

Headers:
```
Authorization: Bearer {token}
Content-Type: application/json
```

Request body:
```json
{
  "session_id": 42,
  "row": 0,
  "col": 0,
  "letter": "A",
  "is_pencil": false
}
```

Response:
```json
{
  "success": true,
  "time_remaining": 1750
}
```

### Validate Word
**POST** `/api/crossword/validate`

Headers:
```
Authorization: Bearer {token}
Content-Type: application/json
```

Request body:
```json
{
  "session_id": 42,
  "number": 1,
  "direction": "across"
}
```

Response:
```json
{
  "is_correct": true,
  "answer": "HELLO",
  "user_answer": "HELLO"
}
```

### Get Game State
**GET** `/api/crossword/state?session_id=42`

Headers:
```
Authorization: Bearer {token}
```

Response:
```json
{
  "session_id": 42,
  "current_answers": {
    "0,0": "H",
    "0,1": "E",
    ...
  },
  "pencil_marks": {
    "1,1": ["X", "Y"],
    ...
  },
  "completed_words": ["1,across", "2,down"],
  "time_remaining": 1750,
  "is_completed": false,
  "is_time_up": false,
  "current_score": 5.5
}
```

### Complete Game
**POST** `/api/crossword/complete`

Headers:
```
Authorization: Bearer {token}
Content-Type: application/json
```

Request body:
```json
{
  "session_id": 42
}
```

Response:
```json
{
  "is_completed": true,
  "final_score": 12.5,
  "words_correct": 10,
  "total_words": 11,
  "time_bonus": 2.5,
  "completion_time": 50
}
```

### Get Leaderboard
**GET** `/api/crossword/leaderboard`

Response:
```json
{
  "leaderboard": [
    {
      "rank": 1,
      "player_name": "Player 1",
      "player_email": "player1@example.com",
      "score": 25.5,
      "words_completed": 11,
      "total_words": 11,
      "completion_time": 45,
      "completed_at": "2024-01-15T10:05:00Z"
    },
    ...
  ]
}
```

## Scoring System

### Points Calculation
- **Per Word**: +1.0 point for each correctly solved word
- **Time Bonus**: +0.1 points for each second remaining
- **No Penalties**: Incorrect answers don't reduce score

### Formula
```
Total Score = (Words Correct × 1.0) + (Time Remaining in seconds × 0.1)
```

### Example
- Words solved: 10 out of 11
- Time taken: 50 seconds (1800 - 50 = 1750 seconds remaining)
- Score = (10 × 1.0) + (1750 × 0.1) = 10 + 175 = **185 points**

## Game State Structure

### Current Answers
Keys are strings in format "row,col", values are single letters in uppercase.

```json
{
  "0,0": "H",
  "0,1": "E",
  "0,2": "L",
  "0,3": "L",
  "0,4": "O"
}
```

### Pencil Marks
Same key format as current answers, values are arrays of tentative letters.

```json
{
  "1,1": ["X", "Y", "Z"],
  "2,3": ["A", "B"]
}
```

### Completed Words
Array of strings in format "number,direction".

```json
["1,across", "2,down", "3,across", "4,down"]
```

## Grid Structure

### Grid Data
Contains metadata about the grid layout.

```json
{
  "size": 9,
  "black_boxes": [0, 1, 2, 9, 10, 11, ...]
}
```

The `black_boxes` array contains indices of blocked cells in a flattened 9×9 array (row-major order).
- Index calculation: `index = row × 9 + col`
- Cell (0, 0) = index 0
- Cell (1, 5) = index 14

### Clues Format
Each clue contains:
- `number`: Clue number shown in the grid
- `text`: The clue to solve
- `length`: Number of letters in answer
- `row`: Starting row (0-indexed)
- `col`: Starting column (0-indexed)
- `answer`: Correct answer (only returned on successful validation)

## Error Responses

### 400 Bad Request
```json
{
  "error": "Description of what was invalid"
}
```

### 401 Unauthorized
```json
{
  "error": "Missing or invalid authorization token"
}
```

### 404 Not Found
```json
{
  "error": "Session not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Description of server error"
}
```

## Implementation Notes

### Game Session Lifecycle
1. User logs in and receives bearer token
2. Client fetches available grids
3. Client calls start endpoint with grid_id
4. Game session created on backend with unique session_id
5. Client updates cells as user plays
6. Client periodically syncs state with backend
7. Client calls validate to check specific words
8. Client calls complete when game ends or time expires
9. Backend calculates final score and stores in leaderboard

### Data Persistence
All game state is persisted in the database:
- Current answers stored in JSON format
- Pencil marks stored as JSON arrays
- Completed words tracked as list
- Score calculated on completion
- Final scores stored in PlayerScore model for leaderboard

### Time Management
- `time_limit`: Duration in seconds (default 1800 = 30 minutes)
- `time_remaining`: Calculated as `time_limit - elapsed_seconds`
- Timer client-side displays countdown
- Backend validates time hasn't expired before allowing updates

### Authentication Flow
1. Login generates short-lived bearer token (24-hour expiration)
2. Token sent in Authorization header for all subsequent requests
3. Backend validates token on every protected endpoint
4. Tokens stored as SHA256 hash in database for security
