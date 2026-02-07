import mysql.connector
import os
import json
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
            connection_timeout=10,
            autocommit=True
        )
    
    def get(self, request):
        print(f"Connecting to DB: {os.getenv('STUDENT_DB_HOST')}:{os.getenv('STUDENT_DB_PORT')}")
        print(f"Database: {os.getenv('STUDENT_DB_NAME')}, User: {os.getenv('STUDENT_DB_USER')}")
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            print("Database connected successfully!")
            
            # Check if tables exist
            cursor.execute("SHOW TABLES LIKE 'crossword%'")
            tables = cursor.fetchall()
            print(f"Found tables: {tables}")
            
            if not tables:
                print("No crossword tables found, creating sample data...")
                return self.create_sample_data_in_db(cursor, conn)
            
            # Fetch crossword grids
            cursor.execute("SELECT * FROM crossword_grids WHERE is_active = 1 LIMIT 5")
            grids = cursor.fetchall()
            print(f"Found {len(grids)} grids")
            
            if not grids:
                print("No grids found, creating sample data...")
                return self.create_sample_data_in_db(cursor, conn)
            
            result = []
            for grid in grids:
                cursor.execute(
                    "SELECT * FROM crossword_clues WHERE grid_id = %s ORDER BY direction, number",
                    (grid['id'],)
                )
                clues = cursor.fetchall()
                print(f"Grid {grid['id']} has {len(clues)} clues")
                
                across_clues = [c for c in clues if c['direction'] == 'across']
                down_clues = [c for c in clues if c['direction'] == 'down']
                
                result.append({
                    'id': grid['id'],
                    'name': grid['name'],
                    'difficulty': grid.get('difficulty', 'medium'),
                    'grid_data': json.loads(grid['grid_data']) if grid.get('grid_data') else self.get_sample_grid(),
                    'clues': {
                        'across': across_clues,
                        'down': down_clues
                    }
                })
            
            cursor.close()
            conn.close()
            print(f"Returning {len(result)} grids")
            
            return JsonResponse({'grids': result})
            
        except Exception as e:
            print(f"Database error: {e}")
            print("Creating tables and sample data...")
            return self.force_create_database_structure()
    
    def create_sample_data_in_db(self, cursor, conn):
        try:
            # Create tables if they don't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS crossword_grids (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    difficulty VARCHAR(20) DEFAULT 'medium',
                    grid_data JSON,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS crossword_clues (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    grid_id INT,
                    number INT,
                    direction VARCHAR(10),
                    clue_text TEXT,
                    answer VARCHAR(50),
                    start_row INT,
                    start_col INT,
                    length INT,
                    FOREIGN KEY (grid_id) REFERENCES crossword_grids(id)
                )
            """)
            
            # Insert sample grid
            cursor.execute("""
                INSERT INTO crossword_grids (name, difficulty, grid_data, is_active) 
                VALUES (%s, %s, %s, %s)
            """, ('Technology Crossword', 'medium', json.dumps(self.get_sample_grid()), True))
            
            grid_id = cursor.lastrowid
            
            # Insert sample clues
            clues_data = [
                (grid_id, 1, 'across', 'Programming language created by Guido van Rossum', 'PYTHON', 0, 0, 6),
                (grid_id, 2, 'across', 'Markup language for web pages', 'HTML', 1, 2, 4),
                (grid_id, 3, 'across', 'Version control system', 'GIT', 2, 0, 3),
                (grid_id, 4, 'across', 'Mobile operating system by Google', 'ANDROID', 2, 8, 7),
                (grid_id, 5, 'across', 'Database query language', 'SQL', 4, 0, 3),
                (grid_id, 1, 'down', 'Structured data format', 'JSON', 0, 0, 4),
                (grid_id, 2, 'down', 'Hypertext Transfer Protocol', 'HTTP', 1, 2, 4),
                (grid_id, 3, 'down', 'Cloud computing platform', 'AWS', 2, 0, 3)
            ]
            
            cursor.executemany("""
                INSERT INTO crossword_clues (grid_id, number, direction, clue_text, answer, start_row, start_col, length)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, clues_data)
            
            conn.commit()
            print("Sample data created successfully!")
            
            # Return the created data
            return JsonResponse({
                'grids': [{
                    'id': grid_id,
                    'name': 'Technology Crossword',
                    'difficulty': 'medium',
                    'grid_data': self.get_sample_grid(),
                    'clues': self.get_sample_clues()
                }]
            })
            
        except Exception as e:
            print(f"Error creating sample data: {e}")
            return self.get_fallback_data()
    
    def force_create_database_structure(self):
        try:
            conn = mysql.connector.connect(
                host=os.getenv('STUDENT_DB_HOST'),
                user=os.getenv('STUDENT_DB_USER'),
                password=os.getenv('STUDENT_DB_PASSWORD'),
                database=os.getenv('STUDENT_DB_NAME'),
                port=int(os.getenv('STUDENT_DB_PORT', 3306)),
                connection_timeout=15
            )
            cursor = conn.cursor(dictionary=True)
            return self.create_sample_data_in_db(cursor, conn)
        except Exception as e:
            print(f"Force create failed: {e}")
            return self.get_fallback_data()
    
    def get_fallback_data(self):
        return JsonResponse({
            'grids': [{
                'id': 1,
                'name': 'Technology Crossword',
                'difficulty': 'medium',
                'grid_data': self.get_sample_grid(),
                'clues': self.get_sample_clues()
            }]
        })
    
    def get_sample_grid(self):
        return {
            '0_0': {'number': 1}, '0_1': {}, '0_2': {}, '0_3': {}, '0_4': {}, '0_5': {}, '0_6': {}, '0_7': {}, '0_8': {},
            '1_0': {}, '1_1': {'blocked': True}, '1_2': {'number': 2}, '1_3': {}, '1_4': {}, '1_5': {}, '1_6': {'blocked': True}, '1_7': {}, '1_8': {},
            '2_0': {'number': 3}, '2_1': {}, '2_2': {}, '2_3': {}, '2_4': {}, '2_5': {}, '2_6': {}, '2_7': {}, '2_8': {'number': 4},
            '3_0': {}, '3_1': {'blocked': True}, '3_2': {}, '3_3': {'blocked': True}, '3_4': {}, '3_5': {'blocked': True}, '3_6': {}, '3_7': {'blocked': True}, '3_8': {},
            '4_0': {'number': 5}, '4_1': {}, '4_2': {}, '4_3': {}, '4_4': {}, '4_5': {}, '4_6': {}, '4_7': {}, '4_8': {}
        }
    
    def get_sample_clues(self):
        return {
            'across': [
                {'number': 1, 'clue_text': 'Programming language created by Guido van Rossum', 'answer': 'PYTHON', 'start_row': 0, 'start_col': 0, 'length': 6},
                {'number': 2, 'clue_text': 'Markup language for web pages', 'answer': 'HTML', 'start_row': 1, 'start_col': 2, 'length': 4},
                {'number': 3, 'clue_text': 'Version control system', 'answer': 'GIT', 'start_row': 2, 'start_col': 0, 'length': 3},
                {'number': 4, 'clue_text': 'Mobile operating system by Google', 'answer': 'ANDROID', 'start_row': 2, 'start_col': 8, 'length': 7},
                {'number': 5, 'clue_text': 'Database query language', 'answer': 'SQL', 'start_row': 4, 'start_col': 0, 'length': 3}
            ],
            'down': [
                {'number': 1, 'clue_text': 'Structured data format', 'answer': 'JSON', 'start_row': 0, 'start_col': 0, 'length': 4},
                {'number': 2, 'clue_text': 'Hypertext Transfer Protocol', 'answer': 'HTTP', 'start_row': 1, 'start_col': 2, 'length': 4},
                {'number': 3, 'clue_text': 'Cloud computing platform', 'answer': 'AWS', 'start_row': 2, 'start_col': 0, 'length': 3}
            ]
        }