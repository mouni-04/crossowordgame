"""
Test script for leaderboard functionality
Run: python manage.py shell < test_leaderboard.py
"""

from django.test import TestCase, Client
from django.utils import timezone
from hackathon.models import AppUser, AppUserMember, GameSession, CrosswordGrid, PlayerScore
from hackathon.game_logic import CrosswordScorer
import json

class LeaderboardTest(TestCase):
    """Test leaderboard endpoints and score calculation"""
    
    def setUp(self):
        """Set up test data"""
        # Create test users and members
        self.user1 = AppUser.objects.create(
            team_no=1,
            username='testuser1',
            email='test1@example.com',
            is_active=True
        )
        
        self.user2 = AppUser.objects.create(
            team_no=2,
            username='testuser2',
            email='test2@example.com',
            is_active=True
        )
        
        self.member1 = AppUserMember.objects.create(
            user=self.user1,
            name='Test Player 1',
            email='player1@example.com'
        )
        
        self.member2 = AppUserMember.objects.create(
            user=self.user2,
            name='Test Player 2',
            email='player2@example.com'
        )
        
        # Create test grid
        self.grid = CrosswordGrid.objects.create(
            name='Test Grid',
            difficulty='medium',
            grid_data={},
            is_active=True
        )
        
        # Create test game sessions
        self.session1 = GameSession.objects.create(
            user=self.user1,
            member=self.member1,
            grid=self.grid,
            is_completed=True,
            score=100,
            completed_words=['word1', 'word2'],
            start_time=timezone.now(),
            end_time=timezone.now()
        )
        
        self.session2 = GameSession.objects.create(
            user=self.user2,
            member=self.member2,
            grid=self.grid,
            is_completed=True,
            score=150,
            completed_words=['word1', 'word2', 'word3'],
            start_time=timezone.now(),
            end_time=timezone.now()
        )
    
    def test_player_scores_creation(self):
        """Test that PlayerScore records are created correctly"""
        # Create player scores
        score1 = PlayerScore.objects.create(
            user=self.user1,
            member=self.member1,
            session=self.session1,
            words_completed=2,
            total_words=5,
            time_bonus=50.0,
            final_score=100.0,
            completion_time=300
        )
        
        score2 = PlayerScore.objects.create(
            user=self.user2,
            member=self.member2,
            session=self.session2,
            words_completed=3,
            total_words=5,
            time_bonus=75.0,
            final_score=150.0,
            completion_time=200
        )
        
        # Verify scores are created
        assert PlayerScore.objects.count() == 2
        assert score1.final_score == 100.0
        assert score2.final_score == 150.0
        print("✓ Player scores created successfully")
    
    def test_leaderboard_ranking(self):
        """Test leaderboard ranking by score"""
        # Create multiple scores
        scores_data = [
            (100.0, 2, 5, 300),
            (150.0, 3, 5, 200),
            (120.0, 2, 5, 250),
        ]
        
        for score_val, words, total, time in scores_data:
            PlayerScore.objects.create(
                user=self.user1,
                member=self.member1,
                session=self.session1,
                words_completed=words,
                total_words=total,
                time_bonus=score_val * 0.5,
                final_score=score_val,
                completion_time=time
            )
        
        # Get top scores
        top_scores = PlayerScore.objects.all().order_by('-final_score')[:3]
        
        assert top_scores[0].final_score == 150.0, "Highest score should be first"
        assert top_scores[1].final_score == 120.0, "Second highest should be second"
        assert top_scores[2].final_score == 100.0, "Third highest should be third"
        print("✓ Leaderboard ranking works correctly")
    
    def test_best_score_per_player(self):
        """Test aggregating best score per player"""
        # Player 1 plays multiple times
        for score_val in [100.0, 150.0, 120.0]:
            PlayerScore.objects.create(
                user=self.user1,
                member=self.member1,
                session=self.session1,
                words_completed=2,
                total_words=5,
                time_bonus=50.0,
                final_score=score_val,
                completion_time=300
            )
        
        # Get best score for player 1
        best_score = PlayerScore.objects.filter(
            member=self.member1
        ).order_by('-final_score').first()
        
        assert best_score.final_score == 150.0, "Best score should be 150"
        print("✓ Best score per player aggregation works")
    
    def test_score_calculation(self):
        """Test score calculation formula"""
        words_correct = 3
        time_remaining = 300  # seconds
        
        expected_score = CrosswordScorer.calculate_score(words_correct, time_remaining)
        
        assert expected_score > 0, "Score should be positive"
        assert isinstance(expected_score, (int, float)), "Score should be numeric"
        print(f"✓ Score calculated: {expected_score} for {words_correct} words and {time_remaining}s remaining")

def run_tests():
    """Run all tests"""
    print("\n=== Running Leaderboard Tests ===\n")
    
    test = LeaderboardTest()
    test.setUp()
    
    try:
        test.test_player_scores_creation()
        test.test_leaderboard_ranking()
        test.test_best_score_per_player()
        test.test_score_calculation()
        
        print("\n✓ All tests passed!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Error running tests: {e}")

if __name__ == '__main__':
    run_tests()
