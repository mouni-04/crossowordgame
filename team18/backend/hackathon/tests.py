from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from hackathon.models import CrosswordGrid, CrosswordClue, GameSession, PlayerScore, AppUser, AppUserMember
import json

class CrosswordGameTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create test user and member
        self.user = AppUser.objects.create(
            team_no=1,
            username='testteam',
            email='test@example.com',
            password_salt_b64='test_salt',
            password_hash_b64='test_hash',
            password_iterations=1000
        )
        
        self.member = AppUserMember.objects.create(
            user=self.user,
            name='Test Player',
            email='player@example.com',
            phone='1234567890'
        )
        
        # Create test crossword grid
        self.grid = CrosswordGrid.objects.create(
            name='Test Grid',
            difficulty='easy',
            grid_data={
                "0_0": {"number": 1}, "0_1": {}, "0_2": {},
                "1_0": {}, "1_1": {"blocked": True}, "1_2": {},
                "2_0": {}, "2_1": {}, "2_2": {}
            }
        )
        
        # Create test clues
        self.clue1 = CrosswordClue.objects.create(
            grid=self.grid,
            number=1,
            direction='across',
            clue_text='Test clue',
            answer='CAT',
            start_row=0,
            start_col=0,
            length=3
        )
        
        self.clue2 = CrosswordClue.objects.create(
            grid=self.grid,
            number=1,
            direction='down',
            clue_text='Another test clue',
            answer='COB',
            start_row=0,
            start_col=0,
            length=3
        )

    def test_crossword_grid_creation(self):
        """Test that crossword grid is created properly"""
        self.assertEqual(self.grid.name, 'Test Grid')
        self.assertEqual(self.grid.difficulty, 'easy')
        self.assertTrue(self.grid.is_active)

    def test_crossword_clue_creation(self):
        """Test that crossword clues are created properly"""
        self.assertEqual(self.clue1.answer, 'CAT')
        self.assertEqual(self.clue1.direction, 'across')
        self.assertEqual(self.clue2.answer, 'COB')
        self.assertEqual(self.clue2.direction, 'down')

    def test_game_session_creation(self):
        """Test game session creation"""
        session = GameSession.objects.create(
            user=self.user,
            member=self.member,
            grid=self.grid
        )
        
        self.assertEqual(session.user, self.user)
        self.assertEqual(session.member, self.member)
        self.assertEqual(session.grid, self.grid)
        self.assertFalse(session.is_completed)
        self.assertTrue(session.is_active)

    def test_game_session_time_properties(self):
        """Test game session time-related properties"""
        session = GameSession.objects.create(
            user=self.user,
            member=self.member,
            grid=self.grid,
            time_limit=1800  # 30 minutes
        )
        
        # Should have time remaining initially
        self.assertGreater(session.time_remaining, 0)
        self.assertFalse(session.is_time_up)

    def test_player_score_creation(self):
        """Test player score creation"""
        session = GameSession.objects.create(
            user=self.user,
            member=self.member,
            grid=self.grid
        )
        
        score = PlayerScore.objects.create(
            user=self.user,
            member=self.member,
            session=session,
            words_completed=2,
            total_words=2,
            time_bonus=10.5,
            final_score=12.5,
            completion_time=300
        )
        
        self.assertEqual(score.words_completed, 2)
        self.assertEqual(score.final_score, 12.5)
        self.assertEqual(score.completion_time, 300)

    def test_user_properties(self):
        """Test user model properties"""
        # Initially no scores
        self.assertEqual(self.user.best_score, 0)
        self.assertEqual(self.user.games_played, 0)
        
        # Create a completed game session
        session = GameSession.objects.create(
            user=self.user,
            member=self.member,
            grid=self.grid,
            is_completed=True
        )
        
        PlayerScore.objects.create(
            user=self.user,
            member=self.member,
            session=session,
            final_score=15.0
        )
        
        # Now should have scores
        self.assertEqual(self.user.best_score, 15.0)
        self.assertEqual(self.user.games_played, 1)

    def test_grid_clue_relationship(self):
        """Test relationship between grid and clues"""
        clues = self.grid.clues.all()
        self.assertEqual(clues.count(), 2)
        
        across_clues = clues.filter(direction='across')
        down_clues = clues.filter(direction='down')
        
        self.assertEqual(across_clues.count(), 1)
        self.assertEqual(down_clues.count(), 1)

class CrosswordAPITestCase(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create test data (similar to above)
        self.user = AppUser.objects.create(
            team_no=1,
            username='testteam',
            email='test@example.com',
            password_salt_b64='test_salt',
            password_hash_b64='test_hash',
            password_iterations=1000
        )
        
        self.member = AppUserMember.objects.create(
            user=self.user,
            name='Test Player',
            email='player@example.com',
            phone='1234567890'
        )
        
        self.grid = CrosswordGrid.objects.create(
            name='Test Grid',
            difficulty='easy',
            grid_data={"0_0": {"number": 1}}
        )

    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data['status'], 'ok')

    def test_crossword_grids_endpoint_unauthorized(self):
        """Test grids endpoint without authentication"""
        response = self.client.get('/api/crossword/grids')
        self.assertEqual(response.status_code, 401)

    def test_crossword_start_endpoint_unauthorized(self):
        """Test start game endpoint without authentication"""
        response = self.client.post('/api/crossword/start')
        self.assertEqual(response.status_code, 401)

    def test_crossword_state_endpoint_unauthorized(self):
        """Test game state endpoint without authentication"""
        response = self.client.get('/api/crossword/state?session_id=1')
        self.assertEqual(response.status_code, 401)

    def test_crossword_update_endpoint_unauthorized(self):
        """Test game update endpoint without authentication"""
        response = self.client.post('/api/crossword/update', {
            'session_id': 1,
            'action': 'update_cell'
        }, content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_crossword_complete_endpoint_unauthorized(self):
        """Test game complete endpoint without authentication"""
        response = self.client.post('/api/crossword/complete', {
            'session_id': 1
        }, content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_crossword_leaderboard_endpoint_unauthorized(self):
        """Test leaderboard endpoint without authentication"""
        response = self.client.get('/api/crossword/leaderboard')
        self.assertEqual(response.status_code, 401)

    def test_crossword_share_endpoint_unauthorized(self):
        """Test share endpoint without authentication"""
        response = self.client.post('/api/crossword/share', {
            'session_id': 1
        }, content_type='application/json')
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    import django
    from django.conf import settings
    from django.test.utils import get_runner
    
    django.setup()
    TestRunner = get_runner(settings)
    test_runner = TestRunner()
    failures = test_runner.run_tests(["hackathon.tests"])