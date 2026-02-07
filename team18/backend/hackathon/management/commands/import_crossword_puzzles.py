from django.core.management.base import BaseCommand
from django.db import connections
from hackathon.models import CrosswordGrid, CrosswordClue
import json


class Command(BaseCommand):
    help = 'Import crossword puzzles from crosswordpuzzlebank to hackathon tables'

    def handle(self, *args, **options):
        student_conn = connections['student']
        cursor = student_conn.cursor()

        # Fetch all active puzzles from crosswordpuzzlebank
        cursor.execute('''
            SELECT id, puzzleID, blackBoxArray, accrossHintArray, downHintArray 
            FROM crosswordpuzzlebank 
            WHERE status = 1
        ''')
        
        puzzles = cursor.fetchall()
        
        if not puzzles:
            self.stdout.write(self.style.WARNING('No puzzles found'))
            return
        
        # Using ORM with using() for student database
        imported = 0
        
        for puzzle in puzzles:
            puzzle_bank_id, puzzle_id, black_box_array, across_hints_json, down_hints_json = puzzle
            
            try:
                # Parse JSON arrays
                across_hints = json.loads(across_hints_json.replace('\r', ''))
                down_hints = json.loads(down_hints_json.replace('\r', ''))
                
                # Create grid data structure (9x9 grid)
                grid_data = {
                    'size': 9,
                    'black_boxes': [int(x) for x in black_box_array.split(',')] if black_box_array else []
                }
                
                # Create or update CrosswordGrid
                grid, created = CrosswordGrid.objects.using('student').get_or_create(
                    name=f'Puzzle {puzzle_id}',
                    defaults={
                        'difficulty': 'medium',
                        'grid_data': grid_data,
                        'is_active': True
                    }
                )
                
                if created:
                    self.stdout.write(f'✓ Created grid: Puzzle {puzzle_id}')
                else:
                    self.stdout.write(f'⊘ Grid already exists: Puzzle {puzzle_id}')
                    continue
                
                # Create clues - Across
                for clue_data in across_hints:
                    try:
                        number = clue_data.get('cellID', '0')
                        hint = clue_data.get('hint', '')
                        answer = clue_data.get('answer', '')
                        length = clue_data.get('answerlength', len(answer))
                        
                        # Calculate start position based on cell ID (simplified)
                        cell_id = int(number)
                        start_row = (cell_id - 1) // 9
                        start_col = (cell_id - 1) % 9
                        
                        CrosswordClue.objects.using('student').create(
                            grid=grid,
                            number=number,
                            direction='across',
                            clue_text=hint,
                            answer=answer,
                            start_row=start_row,
                            start_col=start_col,
                            length=int(length)
                        )
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f'  Across clue error: {e}'))
                
                # Create clues - Down
                for clue_data in down_hints:
                    try:
                        number = clue_data.get('cellID', '0')
                        hint = clue_data.get('hint', '')
                        answer = clue_data.get('answer', '')
                        length = clue_data.get('answerlength', len(answer))
                        
                        # Calculate start position
                        cell_id = int(number)
                        start_row = (cell_id - 1) // 9
                        start_col = (cell_id - 1) % 9
                        
                        CrosswordClue.objects.using('student').create(
                            grid=grid,
                            number=number,
                            direction='down',
                            clue_text=hint,
                            answer=answer,
                            start_row=start_row,
                            start_col=start_col,
                            length=int(length)
                        )
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f'  Down clue error: {e}'))
                
                imported += 1
                across_count = len(across_hints)
                down_count = len(down_hints)
                self.stdout.write(self.style.SUCCESS(
                    f'  ✓ Imported {across_count} across + {down_count} down clues'
                ))
                
            except json.JSONDecodeError as e:
                self.stdout.write(self.style.ERROR(f'JSON parse error for puzzle {puzzle_id}: {e}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error importing puzzle {puzzle_id}: {e}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✓ Successfully imported {imported} puzzles'))
