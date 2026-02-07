from django.urls import path

from .views import (
    ApiLoginView, ApiLogoutView, ApiMeView, ApiOtpRequestView, ApiOtpVerifyView, HealthView,
    CrosswordGridListView, DebugUserView, GameStartView, GameUpdateView, GameValidateView,
    GameCompleteView, GameStateView, LeaderboardView, PlayerStatsView
)

urlpatterns = [
    path('', HealthView.as_view(), name='health'),
    path('debug/user', DebugUserView.as_view(), name='debug_user'),
    path('api/login', ApiLoginView.as_view(), name='api_login'),
    path('api/otp/request', ApiOtpRequestView.as_view(), name='api_otp_request'),
    path('api/otp/verify', ApiOtpVerifyView.as_view(), name='api_otp_verify'),
    path('api/me', ApiMeView.as_view(), name='api_me'),
    path('api/logout', ApiLogoutView.as_view(), name='api_logout'),
    
    # Crossword Game APIs
    path('api/crossword/grids', CrosswordGridListView.as_view(), name='crossword_grids'),
    path('api/crossword/start', GameStartView.as_view(), name='game_start'),
    path('api/crossword/update', GameUpdateView.as_view(), name='game_update'),
    path('api/crossword/validate', GameValidateView.as_view(), name='game_validate'),
    path('api/crossword/complete', GameCompleteView.as_view(), name='game_complete'),
    path('api/crossword/state', GameStateView.as_view(), name='game_state'),
    path('api/crossword/leaderboard', LeaderboardView.as_view(), name='leaderboard'),
    path('api/crossword/player-stats', PlayerStatsView.as_view(), name='player_stats'),
    path('api/crossword/player-stats/<int:player_id>', PlayerStatsView.as_view(), name='player_stats_by_id'),
]
