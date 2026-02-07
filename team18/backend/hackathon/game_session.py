"""
Game Session Model for tracking active games
"""
from django.db import models
from django.utils import timezone
from hackathon.models import AppUser, CrosswordGrid

class GameSession(models.Model):
    """Stores active or completed game sessions"""
    
    GAME_STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
        ('timeout', 'Timeout'),
    ]
    
    # User and Grid info
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='game_sessions')
    grid = models.ForeignKey(CrosswordGrid, on_delete=models.CASCADE, related_name='game_sessions')
    
    # Game state
    status = models.CharField(max_length=20, choices=GAME_STATUS_CHOICES, default='active')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    # Time settings
    time_limit = models.IntegerField(default=1800)  # 30 minutes in seconds
    time_remaining = models.IntegerField(default=1800)
    
    # Game data (JSON for flexibility)
    current_answers = models.JSONField(default=dict)  # {(row,col): letter}
    pencil_marks = models.JSONField(default=dict)     # {(row,col): [letters]}
    completed_words = models.JSONField(default=list)  # [(number, direction)]
    
    # Scoring
    score = models.FloatField(default=0)
    words_correct = models.IntegerField(default=0)
    words_incorrect = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'game_sessions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Game {self.id} - {self.user} - {self.grid.name}"
    
    def get_elapsed_time(self):
        """Calculate elapsed time in seconds"""
        current = timezone.now()
        elapsed = (current - self.start_time).total_seconds()
        return int(elapsed)
    
    def get_time_remaining(self):
        """Calculate time remaining in seconds"""
        elapsed = self.get_elapsed_time()
        remaining = self.time_limit - elapsed
        return max(0, int(remaining))
    
    def is_timed_out(self):
        """Check if time has expired"""
        return self.get_time_remaining() <= 0
