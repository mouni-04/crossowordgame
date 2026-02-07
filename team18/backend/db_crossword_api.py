import mysql.connector
import os
import json
import uuid
import datetime
import random  # For random grid if needed
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name='dispatch')
class DatabaseCrosswordAPI(View):
    def get_db_connection(self):
        return mysql.connector.connect(
            host=os.getenv('STUDENT_DB_HOST'),
            user=os.getenv('STUDENT_DB_USER'),
            password=os.getenv('STUDENT_DB_PASSWORD'),
            database=os.getenv('STUDENT_DB_NAME'),
            port=int(os.getenv('STUDENT_DB_PORT', 3306)),
            autocommit=True
        )

    # GET: List grids (already working, updated table names)
    def get(self, request):
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT * FROM hackathon_crosswordgrid WHERE is_active = 1")
            grids = cursor.fetchall()
            
            result = []
            for grid in grids:
                cursor.execute(
                    "SELECT number, direction, clue_text, answer, start_row, start_col, length "
                    "FROM hackathon_crosswordclue WHERE grid_id = %s ORDER BY direction, number",
                    (grid['id'],)
                )
                clues = cursor.fetchall()
                
                across_clues = [c for c in clues if c['direction'].lower() == 'across']
                down_clues = [c for c in clues if c['direction'].lower() == 'down']
                
                grid_data = json.loads(grid['grid_data']) if grid['grid_data'] else {'size': 9, 'black_boxes': []}
                
                result.append({
                    'id': grid['id'],
                    'name': grid['name'],
                    'difficulty': grid.get('difficulty', 'medium'),
                    'grid_data': grid_data,
                    'clues': {
                        'across': across_clues,
                        'down': down_clues
                    }
                })
            
            cursor.close()
            conn.close()
            
            return JsonResponse({'grids': result})
            
        except Exception as e:
            print(f"GET error: {e}")
            return JsonResponse({'error': str(e)}, status=500)

    # NEW POST: Start game - loads real puzzle from DB
    def post(self, request):
        try:
            data = json.loads(request.body)
            requested_grid_id = data.get('grid_id')
            time_limit = data.get('time_limit', 1800)

            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)

            # If no grid_id, pick random active grid
            if not requested_grid_id:
                cursor.execute("SELECT id FROM hackathon_crosswordgrid WHERE is_active = 1")
                grid_ids = [row['id'] for row in cursor.fetchall()]
                if not grid_ids:
                    return JsonResponse({'error': 'No grids available'}, status=404)
                grid_id = random.choice(grid_ids)
            else:
                grid_id = requested_grid_id

            # Load the grid
            cursor.execute("""
                SELECT id, name, difficulty, grid_data 
                FROM hackathon_crosswordgrid WHERE id = %s AND is_active = 1
            """, (grid_id,))
            grid_row = cursor.fetchone()
            if not grid_row:
                return JsonResponse({'error': 'Grid not found'}, status=404)

            # Load clues
            cursor.execute("""
                SELECT number, clue_text, direction, answer, start_row, start_col, length
                FROM hackathon_crosswordclue WHERE grid_id = %s ORDER BY direction, number
            """, (grid_id,))
            clues_raw = cursor.fetchall()

            across = [c for c in clues_raw if c['direction'].lower() == 'across']
            down = [c for c in clues_raw if c['direction'].lower() == 'down']

            grid_data = json.loads(grid_row['grid_data']) if grid_row['grid_data'] else {'size': 9, 'black_boxes': []}

            session_id = str(uuid.uuid4())[:8]

            cursor.close()
            conn.close()

            return JsonResponse({
                'session_id': session_id,
                'grid': {
                    'id': grid_row['id'],
                    'name': grid_row['name'],
                    'grid_data': grid_data,
                    'clues': {'across': across, 'down': down}
                },
                'clues': {'across': across, 'down': down},
                'time_limit': time_limit,
                'start_time': datetime.datetime.now().isoformat()
            })

        except Exception as e:
            print(f"POST start error: {e}")
            return JsonResponse({'error': str(e)}, status=500)