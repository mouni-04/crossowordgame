from django.core.management.base import BaseCommand
from hackathon.models import CrosswordGrid, CrosswordClue


class Command(BaseCommand):
    help = 'Populate sample crossword grids and clues'

    def handle(self, *args, **options):
        # Sample 9x9 crossword grid
        sample_grid_data = {
            "0_0": {"blocked": True}, "0_1": {"blocked": True}, "0_2": {"number": 1}, "0_3": {}, "0_4": {}, "0_5": {}, "0_6": {"blocked": True}, "0_7": {"blocked": True}, "0_8": {"blocked": True},
            "1_0": {"blocked": True}, "1_1": {"number": 2}, "1_2": {}, "1_3": {}, "1_4": {}, "1_5": {}, "1_6": {}, "1_7": {"blocked": True}, "1_8": {"blocked": True},
            "2_0": {"number": 3}, "2_1": {}, "2_2": {}, "2_3": {}, "2_4": {}, "2_5": {}, "2_6": {}, "2_7": {}, "2_8": {"number": 4},
            "3_0": {}, "3_1": {}, "3_2": {}, "3_3": {"blocked": True}, "3_4": {}, "3_5": {}, "3_6": {}, "3_7": {}, "3_8": {},
            "4_0": {}, "4_1": {}, "4_2": {"number": 5}, "4_3": {}, "4_4": {}, "4_5": {}, "4_6": {"blocked": True}, "4_7": {}, "4_8": {},
            "5_0": {}, "5_1": {}, "5_2": {}, "5_3": {}, "5_4": {}, "5_5": {"blocked": True}, "5_6": {}, "5_7": {}, "5_8": {},
            "6_0": {"number": 6}, "6_1": {}, "6_2": {}, "6_3": {}, "6_4": {}, "6_5": {}, "6_6": {}, "6_7": {}, "6_8": {},
            "7_0": {"blocked": True}, "7_1": {"blocked": True}, "7_2": {}, "7_3": {}, "7_4": {}, "7_5": {}, "7_6": {}, "7_7": {"number": 7}, "7_8": {"blocked": True},
            "8_0": {"blocked": True}, "8_1": {"blocked": True}, "8_2": {"blocked": True}, "8_3": {}, "8_4": {}, "8_5": {}, "8_6": {"blocked": True}, "8_7": {"blocked": True}, "8_8": {"blocked": True}
        }

        # Create sample grid
        grid, created = CrosswordGrid.objects.get_or_create(
            name="Sample Crossword 1",
            defaults={
                'difficulty': 'medium',
                'grid_data': sample_grid_data,
                'is_active': True
            }
        )

        if created:
            self.stdout.write(f"Created grid: {grid.name}")
            
            # Sample clues
            clues_data = [
                # Across clues
                {'number': 1, 'direction': 'across', 'clue_text': 'Feline pet', 'answer': 'CAT', 'start_row': 0, 'start_col': 2, 'length': 3},
                {'number': 2, 'direction': 'across', 'clue_text': 'Large body of water', 'answer': 'OCEAN', 'start_row': 1, 'start_col': 1, 'length': 5},
                {'number': 3, 'direction': 'across', 'clue_text': 'Programming language', 'answer': 'PYTHON', 'start_row': 2, 'start_col': 0, 'length': 6},
                {'number': 5, 'direction': 'across', 'clue_text': 'Musical instrument', 'answer': 'PIANO', 'start_row': 4, 'start_col': 2, 'length': 5},
                {'number': 6, 'direction': 'across', 'clue_text': 'Computer input device', 'answer': 'KEYBOARD', 'start_row': 6, 'start_col': 0, 'length': 8},
                {'number': 7, 'direction': 'across', 'clue_text': 'Canine pet', 'answer': 'DOG', 'start_row': 7, 'start_col': 2, 'length': 3},
                
                # Down clues
                {'number': 1, 'direction': 'down', 'clue_text': 'Vehicle fuel', 'answer': 'COAL', 'start_row': 0, 'start_col': 2, 'length': 4},
                {'number': 2, 'direction': 'down', 'clue_text': 'Breakfast food', 'answer': 'OATMEAL', 'start_row': 1, 'start_col': 1, 'length': 7},
                {'number': 4, 'direction': 'down', 'clue_text': 'Flying insect', 'answer': 'BEE', 'start_row': 2, 'start_col': 8, 'length': 3},
                {'number': 5, 'direction': 'down', 'clue_text': 'Frozen water', 'answer': 'ICE', 'start_row': 4, 'start_col': 2, 'length': 3},
            ]
            
            for clue_data in clues_data:
                CrosswordClue.objects.create(grid=grid, **clue_data)
            
            self.stdout.write(f"Created {len(clues_data)} clues for {grid.name}")
        else:
            self.stdout.write(f"Grid already exists: {grid.name}")

        # Create a second sample grid
        sample_grid_data_2 = {
            "0_0": {"number": 1}, "0_1": {}, "0_2": {}, "0_3": {"blocked": True}, "0_4": {"number": 2}, "0_5": {}, "0_6": {}, "0_7": {}, "0_8": {},
            "1_0": {}, "1_1": {"blocked": True}, "1_2": {}, "1_3": {"blocked": True}, "1_4": {}, "1_5": {"blocked": True}, "1_6": {}, "1_7": {"blocked": True}, "1_8": {},
            "2_0": {}, "2_1": {}, "2_2": {"number": 3}, "2_3": {}, "2_4": {}, "2_5": {}, "2_6": {}, "2_7": {}, "2_8": {},
            "3_0": {"blocked": True}, "3_1": {"blocked": True}, "3_2": {}, "3_3": {"blocked": True}, "3_4": {}, "3_5": {"blocked": True}, "3_6": {}, "3_7": {"blocked": True}, "3_8": {"blocked": True},
            "4_0": {"number": 4}, "4_1": {}, "4_2": {}, "4_3": {}, "4_4": {}, "4_5": {}, "4_6": {}, "4_7": {}, "4_8": {"number": 5},
            "5_0": {"blocked": True}, "5_1": {"blocked": True}, "5_2": {}, "5_3": {"blocked": True}, "5_4": {}, "5_5": {"blocked": True}, "5_6": {}, "5_7": {"blocked": True}, "5_8": {"blocked": True},
            "6_0": {"number": 6}, "6_1": {}, "6_2": {}, "6_3": {}, "6_4": {}, "6_5": {}, "6_6": {}, "6_7": {}, "6_8": {},
            "7_0": {}, "7_1": {"blocked": True}, "7_2": {}, "7_3": {"blocked": True}, "7_4": {}, "7_5": {"blocked": True}, "7_6": {}, "7_7": {"blocked": True}, "7_8": {},
            "8_0": {}, "8_1": {}, "8_2": {}, "8_3": {"blocked": True}, "8_4": {"number": 7}, "8_5": {}, "8_6": {}, "8_7": {}, "8_8": {}
        }

        grid2, created2 = CrosswordGrid.objects.get_or_create(
            name="Sample Crossword 2",
            defaults={
                'difficulty': 'hard',
                'grid_data': sample_grid_data_2,
                'is_active': True
            }
        )

        if created2:
            self.stdout.write(f"Created grid: {grid2.name}")
            
            clues_data_2 = [
                # Across clues
                {'number': 1, 'direction': 'across', 'clue_text': 'Red fruit', 'answer': 'APPLE', 'start_row': 0, 'start_col': 0, 'length': 3},
                {'number': 2, 'direction': 'across', 'clue_text': 'Web browser', 'answer': 'CHROME', 'start_row': 0, 'start_col': 4, 'length': 5},
                {'number': 3, 'direction': 'across', 'clue_text': 'Social media platform', 'answer': 'TWITTER', 'start_row': 2, 'start_col': 2, 'length': 7},
                {'number': 4, 'direction': 'across', 'clue_text': 'Database query language', 'answer': 'SQL', 'start_row': 4, 'start_col': 0, 'length': 9},
                {'number': 5, 'direction': 'across', 'clue_text': 'Mobile OS', 'answer': 'ANDROID', 'start_row': 4, 'start_col': 8, 'length': 1},
                {'number': 6, 'direction': 'across', 'clue_text': 'Version control system', 'answer': 'GIT', 'start_row': 6, 'start_col': 0, 'length': 9},
                {'number': 7, 'direction': 'across', 'clue_text': 'JavaScript framework', 'answer': 'REACT', 'start_row': 8, 'start_col': 4, 'length': 5},
                
                # Down clues
                {'number': 1, 'direction': 'down', 'clue_text': 'Programming concept', 'answer': 'API', 'start_row': 0, 'start_col': 0, 'length': 9},
                {'number': 2, 'direction': 'down', 'clue_text': 'Cloud platform', 'answer': 'AWS', 'start_row': 0, 'start_col': 4, 'length': 9},
                {'number': 3, 'direction': 'down', 'clue_text': 'Markup language', 'answer': 'HTML', 'start_row': 2, 'start_col': 2, 'length': 7},
            ]
            
            for clue_data in clues_data_2:
                CrosswordClue.objects.create(grid=grid2, **clue_data)
            
            self.stdout.write(f"Created {len(clues_data_2)} clues for {grid2.name}")
        else:
            self.stdout.write(f"Grid already exists: {grid2.name}")

        self.stdout.write(self.style.SUCCESS('Successfully populated crossword data'))