from django.http import JsonResponse
from django.views import View

class SimpleHealthView(View):
    def get(self, request):
        return JsonResponse({'status': 'ok', 'message': 'Backend is working!'})

class SimpleCrosswordView(View):
    def get(self, request):
        # Return mock crossword data
        return JsonResponse({
            'grids': [
                {'id': 1, 'name': 'Sample Crossword', 'difficulty': 'easy'}
            ]
        })
    
    def post(self, request):
    # Mock game start - FIXED VERSION
        return JsonResponse({
            'session_id': 1,
            'grid': {
                'id': 1,
                'name': 'Sample Crossword',
                'difficulty': 'easy',
                'grid_data': {
                    'size': 9,
                    'black_boxes': [4, 7, 10, 16, 19, 25, 28, 31, 37, 43, 46, 52, 58, 61, 67, 70, 76]
                },
                'clues': {
                    'across': [
                        {
                            'number': 1,
                            'text': 'Feline pet',
                            'answer': 'CAT',
                            'row': 0,
                            'col': 0,
                            'length': 3,
                            'start_row': 0,
                            'start_col': 0
                        }
                    ],
                    'down': [
                        {
                            'number': 1,
                            'text': 'Vehicle fuel',
                            'answer': 'COAL',
                            'row': 0,
                            'col': 0,
                            'length': 4,
                            'start_row': 0,
                            'start_col': 0
                        }
                    ]
                }
            },
            'time_limit': 1800
        })