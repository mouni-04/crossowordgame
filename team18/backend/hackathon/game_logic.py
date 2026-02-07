"""
Game Logic Module for Crossword Game
Handles validation, scoring, and game state management
"""

class CrosswordValidator:
    """Validates crossword entries and intersections"""
    
    @staticmethod
    def validate_word(word, clue_answer):
        """
        Validate if a word matches the expected answer
        
        Args:
            word: Player's input word
            clue_answer: Correct answer from clue
            
        Returns:
            bool: True if word is correct
        """
        if not word or not clue_answer:
            return False
        return word.upper().strip() == clue_answer.upper().strip()
    
    @staticmethod
    def check_intersections(grid_answers, clues):
        """
        Check if intersecting words are valid
        Words intersect at certain cells; letters must match
        
        Args:
            grid_answers: Dict of cell coordinates to letters {(row,col): letter}
            clues: List of clues with position information
            
        Returns:
            dict: Validation result with errors if any
        """
        errors = []
        
        for i, clue1 in enumerate(clues):
            for clue2 in clues[i+1:]:
                # Check if clues intersect
                intersections = CrosswordValidator._find_intersections(clue1, clue2)
                
                for row1, col1, row2, col2 in intersections:
                    letter1 = grid_answers.get((row1, col1), '')
                    letter2 = grid_answers.get((row2, col2), '')
                    
                    if letter1 and letter2 and letter1 != letter2:
                        errors.append({
                            'type': 'intersection_mismatch',
                            'clue1': clue1['number'],
                            'clue2': clue2['number'],
                            'position': (row1, col1)
                        })
        
        return {'valid': len(errors) == 0, 'errors': errors}
    
    @staticmethod
    def _find_intersections(clue1, clue2):
        """
        Find intersection points between two clues
        """
        intersections = []
        
        # Get cells for each clue
        cells1 = CrosswordValidator._get_clue_cells(clue1)
        cells2 = CrosswordValidator._get_clue_cells(clue2)
        
        # Find common cells
        for idx1, (r1, c1) in enumerate(cells1):
            for idx2, (r2, c2) in enumerate(cells2):
                if r1 == r2 and c1 == c2:
                    intersections.append((r1, c1, r2, c2))
        
        return intersections
    
    @staticmethod
    def _get_clue_cells(clue):
        """
        Get all cells (coordinates) for a clue based on direction
        """
        cells = []
        start_row = clue.get('row', clue.get('start_row'))
        start_col = clue.get('col', clue.get('start_col'))
        length = clue.get('length')
        direction = clue.get('direction', 'across')
        
        for i in range(length):
            if direction == 'across':
                cells.append((start_row, start_col + i))
            else:  # down
                cells.append((start_row + i, start_col))
        
        return cells


class CrosswordScorer:
    """Calculates game scores based on rules"""
    
    POINTS_PER_WORD = 1
    POINTS_PER_SECOND = 0.1
    
    @staticmethod
    def calculate_score(words_correct, time_remaining):
        """
        Calculate total score
        Rules:
        - +1 point for each word correctly solved
        - +0.1 points for every second remaining
        - No negative marking
        
        Args:
            words_correct: Number of correctly solved words
            time_remaining: Seconds remaining on timer
            
        Returns:
            float: Total score
        """
        word_score = words_correct * CrosswordScorer.POINTS_PER_WORD
        time_score = max(0, time_remaining) * CrosswordScorer.POINTS_PER_SECOND
        
        return round(word_score + time_score, 2)
    
    @staticmethod
    def calculate_word_score(time_to_solve):
        """
        Calculate score for a single word based on time taken
        """
        return CrosswordScorer.POINTS_PER_WORD
    
    @staticmethod
    def get_time_bonus(time_remaining):
        """
        Calculate bonus for remaining time
        """
        return max(0, time_remaining * CrosswordScorer.POINTS_PER_SECOND)


class GameStateManager:
    """Manages game state and session data"""
    
    @staticmethod
    def initialize_game(grid, time_limit=1800):
        """
        Initialize a new game session
        
        Args:
            grid: Crossword grid object
            time_limit: Time in seconds (default 30 minutes)
            
        Returns:
            dict: Game state
        """
        return {
            'grid_id': grid.id,
            'grid_name': grid.name,
            'current_answers': {},  # {(row,col): letter}
            'pencil_marks': {},      # {(row,col): [tentative_letters]}
            'completed_words': [],   # [(number, direction)]
            'incorrect_words': [],   # [(number, direction)]
            'start_time': None,
            'end_time': None,
            'time_limit': time_limit,
            'score': 0,
            'is_completed': False,
            'is_time_up': False
        }
    
    @staticmethod
    def update_cell(game_state, row, col, letter, is_pencil=False):
        """
        Update a single cell in the game
        
        Args:
            game_state: Current game state
            row: Row coordinate
            col: Column coordinate
            letter: Character to place (or '' to clear)
            is_pencil: Whether this is pencil mode entry
            
        Returns:
            dict: Updated game state
        """
        key = (row, col)
        
        if is_pencil:
            if key not in game_state['pencil_marks']:
                game_state['pencil_marks'][key] = []
            
            if letter and letter not in game_state['pencil_marks'][key]:
                game_state['pencil_marks'][key].append(letter)
            elif letter == '':
                game_state['pencil_marks'][key] = []
        else:
            # Clear pencil marks when finalizing
            if key in game_state['pencil_marks']:
                del game_state['pencil_marks'][key]
            
            game_state['current_answers'][key] = letter.upper() if letter else ''
        
        return game_state
    
    @staticmethod
    def mark_word_complete(game_state, number, direction):
        """
        Mark a word as completed
        """
        word_key = (number, direction)
        if word_key not in game_state['completed_words']:
            game_state['completed_words'].append(word_key)
        
        return game_state
    
    @staticmethod
    def check_game_complete(game_state, clues):
        """
        Check if the game is complete (all words filled)
        
        Args:
            game_state: Current game state
            clues: List of all clues
            
        Returns:
            bool: True if game is complete
        """
        total_clues = len(clues)
        completed_clues = len(game_state['completed_words'])
        
        return completed_clues >= total_clues
