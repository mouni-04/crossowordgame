from django.db import models
from django.utils import timezone
import json


class CrosswordGrid(models.Model):
    name = models.CharField(max_length=255)
    difficulty = models.CharField(max_length=20, choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')], default='medium')
    grid_data = models.JSONField()  # 9x9 grid structure
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} ({self.difficulty})"


class CrosswordClue(models.Model):
    grid = models.ForeignKey(CrosswordGrid, on_delete=models.CASCADE, related_name='clues')
    number = models.PositiveIntegerField()
    direction = models.CharField(max_length=10, choices=[('across', 'Across'), ('down', 'Down')])
    clue_text = models.TextField()
    answer = models.CharField(max_length=50)
    start_row = models.PositiveIntegerField()
    start_col = models.PositiveIntegerField()
    length = models.PositiveIntegerField()
    
    class Meta:
        unique_together = ['grid', 'number', 'direction']
        indexes = [
            models.Index(fields=['grid', 'direction']),
        ]
    
    def __str__(self):
        return f"{self.number} {self.direction}: {self.clue_text[:50]}"


class GameSession(models.Model):
    user = models.ForeignKey('AppUser', on_delete=models.CASCADE, related_name='game_sessions')
    member = models.ForeignKey('AppUserMember', on_delete=models.CASCADE, related_name='game_sessions')
    grid = models.ForeignKey(CrosswordGrid, on_delete=models.CASCADE, related_name='sessions')
    
    # Game state
    current_answers = models.JSONField(default=dict)  # Store user's current answers
    pencil_marks = models.JSONField(default=dict)  # Store pencil mode entries
    completed_words = models.JSONField(default=list)  # Track completed words
    
    # Timing and scoring
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    time_limit = models.PositiveIntegerField(default=1800)  # 30 minutes in seconds
    score = models.PositiveIntegerField(default=0)
    
    # Status
    is_completed = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['is_completed', 'score']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.grid.name}"
    
    @property
    def time_remaining(self):
        if self.end_time:
            return 0
        elapsed = (timezone.now() - self.start_time).total_seconds()
        return max(0, self.time_limit - elapsed)
    
    @property
    def is_time_up(self):
        return self.time_remaining <= 0


class PlayerScore(models.Model):
    user = models.ForeignKey('AppUser', on_delete=models.CASCADE, related_name='scores')
    member = models.ForeignKey('AppUserMember', on_delete=models.CASCADE, related_name='scores')
    session = models.OneToOneField(GameSession, on_delete=models.CASCADE, related_name='final_score')
    
    words_completed = models.PositiveIntegerField(default=0)
    total_words = models.PositiveIntegerField(default=0)
    time_bonus = models.FloatField(default=0.0)
    final_score = models.FloatField(default=0.0)
    completion_time = models.PositiveIntegerField(null=True, blank=True)  # seconds taken
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        indexes = [
            models.Index(fields=['final_score', 'created_at']),
            models.Index(fields=['user', 'final_score']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.final_score} points"


class AppUser(models.Model):
    team_no = models.PositiveIntegerField(unique=True, null=True, blank=True)
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(max_length=254, unique=True, null=True, blank=True)
    phone = models.CharField(max_length=32, unique=True, null=True, blank=True)

    password_salt_b64 = models.CharField(max_length=64)
    password_hash_b64 = models.CharField(max_length=128)
    password_iterations = models.PositiveIntegerField()

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.username
    
    @property
    def best_score(self):
        best = self.scores.order_by('-final_score').first()
        return best.final_score if best else 0
    
    @property
    def games_played(self):
        return self.game_sessions.filter(is_completed=True).count()


class AppUserMember(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='members')
    member_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=254, null=True, blank=True)
    phone = models.CharField(max_length=32)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'phone'], name='uniq_member_phone_per_team'),
        ]
        indexes = [
            models.Index(fields=['user', 'phone']),
        ]

    def __str__(self) -> str:
        return f'{self.user.username}:{self.phone}'


class AuthSession(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='sessions')
    member = models.ForeignKey(AppUserMember, on_delete=models.CASCADE, related_name='sessions', null=True, blank=True)
    token_hash = models.CharField(max_length=64, unique=True)

    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'expires_at']),
            models.Index(fields=['member', 'expires_at']),
        ]

    def is_valid(self) -> bool:
        if self.revoked_at is not None:
            return False
        return self.expires_at > timezone.now()


class OtpChallenge(models.Model):
    identifier = models.CharField(max_length=255)
    member = models.ForeignKey(AppUserMember, on_delete=models.CASCADE, related_name='otp_challenges', null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['identifier', 'expires_at']),
            models.Index(fields=['member', 'expires_at']),
            models.Index(fields=['expires_at']),
        ]

    def is_valid(self) -> bool:
        if self.consumed_at is not None:
            return False
        return self.expires_at > timezone.now()
