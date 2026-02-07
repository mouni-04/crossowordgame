#!/usr/bin/env python
"""
Fix crossword grids by calculating and inserting black_boxes data.
This script analyzes the clue positions and generates proper black box patterns
for a standard crossword grid.
"""

import os
import sys
import django
import json
from django.db import connections

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from hackathon.models import CrosswordGrid, CrosswordClue


def calculate_black_boxes(grid_id):
    """
    Calculate black boxes for a grid based on clue positions.
    
    Strategy:
    1. Find all cells that are START positions of clues (these are WHITE)
    2. Find all cells that are PART OF answers (these are WHITE)
    3. All other cells are BLACK
    """
    grid = CrosswordGrid.objects.using('student').get(id=grid_id)
    clues = CrosswordClue.objects.using('student').filter(grid=grid)
    
    # Track all fillable cells (9x9 = 81 cells, indices 0-80)
    grid_size = 9
    total_cells = grid_size * grid_size
    fillable_cells = set()
    
    print(f"\n  Analyzing grid {grid_id}: {grid.name}")
    print(f"  Total clues: {clues.count()}")
    
    # Mark all cells that are part of any clue answer
    for clue in clues:
        start_row = clue.start_row
        start_col = clue.start_col
        length = clue.length
        direction = clue.direction
        
        if direction == 'across':
            for col_offset in range(length):
                col = start_col + col_offset
                if 0 <= col < grid_size:
                    cell_index = start_row * grid_size + col
                    fillable_cells.add(cell_index)
                    
        elif direction == 'down':
            for row_offset in range(length):
                row = start_row + row_offset
                if 0 <= row < grid_size:
                    cell_index = row * grid_size + start_col
                    fillable_cells.add(cell_index)
    
    # Black boxes are all cells NOT in fillable_cells
    black_boxes = [i for i in range(total_cells) if i not in fillable_cells]
    
    print(f"  Fillable cells (white): {len(fillable_cells)}")
    print(f"  Black boxes: {len(black_boxes)}")
    
    # Visualize the grid
    print(f"\n  Grid visualization (W=white, B=black):")
    for row in range(grid_size):
        row_str = "    "
        for col in range(grid_size):
            cell_index = row * grid_size + col
            if cell_index in fillable_cells:
                row_str += "W "
            else:
                row_str += "B "
        print(row_str)
    
    # Update grid_data with black_boxes
    try:
        grid_data = json.loads(grid.grid_data) if grid.grid_data else {}
    except:
        grid_data = {}
    
    grid_data['size'] = grid_size
    grid_data['black_boxes'] = black_boxes
    
    grid.grid_data = json.dumps(grid_data)
    grid.save(using='student')
    
    print(f"  ✓ Updated grid_data with {len(black_boxes)} black boxes")
    return len(black_boxes)


def main():
    """Main function to fix all grids"""
    print("=" * 60)
    print("Crossword Grid Black Box Fixer")
    print("=" * 60)
    
    try:
        # Get all active grids
        grids = CrosswordGrid.objects.using('student').filter(is_active=True)
        
        if not grids.exists():
            print("✗ No active grids found!")
            return
        
        print(f"\nFound {grids.count()} active grids\n")
        
        total_black_boxes = 0
        for grid in grids:
            try:
                black_box_count = calculate_black_boxes(grid.id)
                total_black_boxes += black_box_count
            except Exception as e:
                print(f"  ✗ Error processing grid {grid.id}: {e}")
                import traceback
                traceback.print_exc()
        
        print("\n" + "=" * 60)
        print(f"✓ Successfully fixed all grids!")
        print(f"  Total black boxes added: {total_black_boxes}")
        print("=" * 60)
        
    except Exception as e:
        print(f"✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
