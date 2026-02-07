from django.urls import path
from simple_views import SimpleHealthView, SimpleCrosswordView
from db_api_fixed import DatabaseCrosswordAPI
from django.http import JsonResponse
from django.views import View
import json

class MockLoginView(View):
    def post(self, request):
        return JsonResponse({
            'token': 'mock_token_123',
            'expires_at': '2026-01-20T00:00:00Z',
            'user': {'id': 1, 'username': 'testuser'}
        })

class MockMeView(View):
    def get(self, request):
        return JsonResponse({
            'user': {'id': 1, 'username': 'testuser', 'team_no': 18},
            'member': {'id': 1, 'name': 'Test Player', 'email': 'test@example.com', 'phone': '1234567890'}
        })

class MockGameStateView(View):
    def get(self, request):
        return JsonResponse({
            'session_id': 1,
            'current_answers': {},
            'pencil_marks': {},
            'completed_words': [],
            'score': 0,
            'time_remaining': 1800,
            'is_completed': False,
            'is_time_up': False
        })

class MockGameUpdateView(View):
    def post(self, request):
        return JsonResponse({
            'success': True,
            'current_answers': {},
            'pencil_marks': {},
            'score': 0
        })

class MockLeaderboardView(View):
    def get(self, request):
        return JsonResponse({
            'leaderboard': [
                {
                    'rank': 1,
                    'team_no': 18,
                    'player_name': 'Test Player',
                    'final_score': 15.5,
                    'words_completed': 10,
                    'total_words': 12,
                    'completion_time': 300,
                    'created_at': '2026-01-19T21:00:00Z'
                }
            ]
        })

class MockCompleteView(View):
    def post(self, request):
        return JsonResponse({
            'final_score': 15.5,
            'words_completed': 10,
            'total_words': 12,
            'time_bonus': 5.5,
            'completion_time': 300,
            'score_id': 1
        })

class MockShareView(View):
    def post(self, request):
        return JsonResponse({
            'share_text': '🧩 Crossword Complete!\n⭐ Score: 15.5\n⏱️ Time: 300s\n🎯 Words: 10',
            'share_pattern': '🟩🟩🟩\n🟩⬛🟩\n🟩🟩🟩',
            'grid_name': 'Sample Crossword'
        })

urlpatterns = [
    path('', SimpleHealthView.as_view()),
    path('api/login', MockLoginView.as_view()),
    path('api/me', MockMeView.as_view()),
    path('api/crossword/grids', DatabaseCrosswordAPI.as_view()),  # Use database API
    path('api/crossword/start', DatabaseCrosswordAPI.as_view()),
    path('api/crossword/state', MockGameStateView.as_view()),
    path('api/crossword/update', MockGameUpdateView.as_view()),
    path('api/crossword/complete', MockCompleteView.as_view()),
    path('api/crossword/leaderboard', MockLeaderboardView.as_view()),
    path('api/crossword/share', MockShareView.as_view()),
]