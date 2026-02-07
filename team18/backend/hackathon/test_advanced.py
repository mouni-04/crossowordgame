"""
Advanced test suite for Crossword Game - Edge cases and boundary conditions
Run with: python manage.py test hackathon.test_advanced
"""

from django.test import TestCase, Client
from django.utils import timezone
from datetime import timedelta
import json
import hashlib
import base64
import secrets

from hackathon.models import (
    AppUser, AppUserMember, AuthSession, CrosswordGrid, 
    CrosswordClue, GameSession, PlayerScore
)
from hackathon.game_logic import CrosswordValidator, CrosswordScorer


class PencilModeTest(TestCase):
    """Test pencil mode functionality"""
    
    def setUp(self):
        self.database = 'student'
        
        # Create test user
        self.user = AppUser.objects.using(self.database).create(
            team_no=99,
            username='penciltest',
            email='pencil@test.com',
            password_salt_b64='',
            password_hash_b64='',
            password_iterations=100000,
            is_active=True
        )
        
        # Create token
        self.token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(self.token.encode()).hexdigest()
        
        self.member = AppUserMember.objects.using(self.database).create(
            user=self.user,
            name='Pencil Tester',
            email='pencil@test.com',
            phone='1234567890'
        )
        
        AuthSession.objects.using(self.database).create(
            user=self.user,
            member=self.member,
            token_hash=token_hash,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        # Create grid and clues
        self.grid = CrosswordGrid.objects.using(self.database).create(
            name='Pencil Test Grid',
            difficulty='easy',
            grid_data=json.dumps({'size': 9, 'black_boxes': []}),
            is_active=True
        )
        
        self.clue = CrosswordClue.objects.using(self.database).create(
            grid=self.grid,
            number=1,
            direction='across',
            clue_text='Test',
            answer='HELLO',
            start_row=0,
            start_col=0,
            length=5
        )
    
    def get_auth_header(self):
        return {'HTTP_AUTHORIZATION': f'Bearer {self.token}'}
    
    def test_pencil_mode_multiple_letters(self):
        """Test that pencil mode can store multiple tentative letters"""
        client = Client()
        
        # Start game
        start_response = client.post(
            '/api/crossword/start',
            json.dumps({'grid_id': self.grid.id}),
            content_type='application/json',
            **self.get_auth_header()
        )
        session_id = json.loads(start_response.content)['session_id']
        
        # Add multiple pencil letters to same cell
        response1 = client.post(
            '/api/crossword/update',
            json.dumps({
                'session_id': session_id,
                'row': 0,
                'col': 0,
                'letter': 'H',
                'is_pencil': True
            }),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        response2 = client.post(
            '/api/crossword/update',
            json.dumps({
                'session_id': session_id,
                'row': 0,
                'col': 0,
                'letter': 'X',
                'is_pencil': True
            }),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        # Get state
        state_response = client.get(
            f'/api/crossword/state?session_id={session_id}',
            **self.get_auth_header()
        )
        
        state = json.loads(state_response.content)
        pencil_marks = state['pencil_marks']
        
        # Check that both letters are stored
        self.assertIn('0,0', pencil_marks)
        self.assertIn('H', pencil_marks['0,0'])
        self.assertIn('X', pencil_marks['0,0'])
    
    def test_pencil_mode_clears_on_finalization(self):
        """Test that pencil marks are cleared when final answer is entered"""
        client = Client()
        
        # Start game
        start_response = client.post(
            '/api/crossword/start',
            json.dumps({'grid_id': self.grid.id}),
            content_type='application/json',
            **self.get_auth_header()
        )
        session_id = json.loads(start_response.content)['session_id']
        
        # Add pencil mark
        client.post(
            '/api/crossword/update',
            json.dumps({
                'session_id': session_id,
                'row': 0,
                'col': 0,
                'letter': 'X',
                'is_pencil': True
            }),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        # Finalize answer
        client.post(
            '/api/crossword/update',
            json.dumps({
                'session_id': session_id,
                'row': 0,
                'col': 0,
                'letter': 'H',
                'is_pencil': False
            }),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        # Get state
        state_response = client.get(
            f'/api/crossword/state?session_id={session_id}',
            **self.get_auth_header()
        )
        
        state = json.loads(state_response.content)
        
        # Check final answer is recorded and pencil mark cleared
        self.assertEqual(state['current_answers']['0,0'], 'H')
        self.assertNotIn('0,0', state['pencil_marks'])


class TimeoutTest(TestCase):
    """Test timeout and time management"""
    
    def setUp(self):
        self.database = 'student'
        self.client = Client()
        
        self.user = AppUser.objects.using(self.database).create(
            team_no=99,
            username='timeouttest',
            email='timeout@test.com',
            password_salt_b64='',
            password_hash_b64='',
            password_iterations=100000,
            is_active=True
        )
        
        self.token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(self.token.encode()).hexdigest()
        
        self.member = AppUserMember.objects.using(self.database).create(
            user=self.user,
            name='Timeout Tester',
            email='timeout@test.com',
            phone='1234567890'
        )
        
        AuthSession.objects.using(self.database).create(
            user=self.user,
            member=self.member,
            token_hash=token_hash,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        self.grid = CrosswordGrid.objects.using(self.database).create(
            name='Timeout Test Grid',
            difficulty='easy',
            grid_data=json.dumps({'size': 9}),
            is_active=True
        )
    
    def get_auth_header(self):
        return {'HTTP_AUTHORIZATION': f'Bearer {self.token}'}
    
    def test_time_up_prevents_updates(self):
        """Test that expired sessions cannot be updated"""
        # Start game with very short timer
        start_response = self.client.post(
            '/api/crossword/start',
            json.dumps({'grid_id': self.grid.id, 'time_limit': 1}),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        session_id = json.loads(start_response.content)['session_id']
        
        # Get session and manually set it to expired
        session = GameSession.objects.using(self.database).get(id=session_id)
        session.start_time = timezone.now() - timedelta(seconds=10)
        session.save(using=self.database)
        
        # Try to update
        response = self.client.post(
            '/api/crossword/update',
            json.dumps({
                'session_id': session_id,
                'row': 0,
                'col': 0,
                'letter': 'A',
                'is_pencil': False
            }),
            content_type='application/json',
            **self.get_auth_header()
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertIn('Time expired', data['error'])


class InterlockingLetterTest(TestCase):
    """Test interlocking letter validation"""
    
    def test_intersection_validation(self):
        """Test that intersecting words have matching letters"""
        clue1 = {
            'number': 1,
            'direction': 'across',
            'row': 0,
            'col': 0,
            'length': 5,
            'answer': 'HELLO'
        }
        
        clue2 = {
            'number': 1,
            'direction': 'down',
            'row': 0,
            'col': 0,
            'length': 5,
            'answer': 'HOUSE'
        }
        
        # H matches H at intersection (0,0) - OK
        grid_answers = {
            (0, 0): 'H',  # across letter 0, down letter 0
            (0, 1): 'E',
            (0, 2): 'L',
            (0, 3): 'L',
            (0, 4): 'O',
            (1, 0): 'O',
            (2, 0): 'U',
            (3, 0): 'S',
            (4, 0): 'E'
        }
        
        intersections = CrosswordValidator._find_intersections(clue1, clue2)
        self.assertEqual(len(intersections), 1)
        self.assertEqual(intersections[0], (0, 0, 0, 0))


class ScoringEdgeCasesTest(TestCase):
    """Test scoring calculations for edge cases"""
    
    def test_score_with_zero_time_remaining(self):
        """Test score when time expires"""
        score = CrosswordScorer.calculate_score(5, 0)
        expected = (5 * 1.0) + (0 * 0.1)
        self.assertEqual(score, expected)
    
    def test_score_with_full_time_remaining(self):
        """Test score with maximum time bonus"""
        score = CrosswordScorer.calculate_score(11, 1800)
        expected = (11 * 1.0) + (1800 * 0.1)
        self.assertEqual(score, expected)
    
    def test_score_with_no_words_correct(self):
        """Test score when no words are completed"""
        score = CrosswordScorer.calculate_score(0, 1800)
        expected = (0 * 1.0) + (1800 * 0.1)
        self.assertEqual(score, expected)
    
    def test_score_precision(self):
        """Test that scoring maintains precision to 2 decimal places"""
        score = CrosswordScorer.calculate_score(3, 755)
        # (3 * 1.0) + (755 * 0.1) = 3 + 75.5 = 78.5
        self.assertEqual(score, 78.5)


class WordValidationEdgeCasesTest(TestCase):
    """Test word validation edge cases"""
    
    def test_partial_word_validation(self):
        """Test that incomplete words are not marked correct"""
        word = 'HE'
        answer = 'HELLO'
        is_valid = CrosswordValidator.validate_word(word, answer)
        self.assertFalse(is_valid)
    
    def test_case_insensitive_validation(self):
        """Test that validation is case insensitive"""
        word = 'hello'
        answer = 'HELLO'
        is_valid = CrosswordValidator.validate_word(word, answer)
        self.assertTrue(is_valid)
    
    def test_whitespace_handling(self):
        """Test that extra whitespace is handled correctly"""
        word = '  HELLO  '
        answer = 'HELLO'
        is_valid = CrosswordValidator.validate_word(word, answer)
        self.assertTrue(is_valid)
    
    def test_empty_word_validation(self):
        """Test that empty words are not valid"""
        word = ''
        answer = 'HELLO'
        is_valid = CrosswordValidator.validate_word(word, answer)
        self.assertFalse(is_valid)


class LeaderboardTest(TestCase):
    """Test leaderboard ranking and filtering"""
    
    def setUp(self):
        self.database = 'student'
        self.client = Client()
        
        # Create multiple users with different scores
        for i in range(5):
            user = AppUser.objects.using(self.database).create(
                team_no=100 + i,
                username=f'user{i}',
                email=f'user{i}@test.com',
                password_salt_b64='',
                password_hash_b64='',
                password_iterations=100000
            )
            
            member = AppUserMember.objects.using(self.database).create(
                user=user,
                name=f'Player {i}',
                email=f'player{i}@test.com',
                phone=f'123456789{i}'
            )
            
            grid = CrosswordGrid.objects.using(self.database).create(
                name=f'Grid {i}',
                difficulty='easy',
                grid_data=json.dumps({'size': 9}),
                is_active=True
            )
            
            session = GameSession.objects.using(self.database).create(
                user=user,
                member=member,
                grid=grid,
                is_completed=True,
                end_time=timezone.now(),
                score=100 + (i * 10)  # Scores: 100, 110, 120, 130, 140
            )
            
            PlayerScore.objects.using(self.database).create(
                user=user,
                member=member,
                session=session,
                words_completed=10,
                total_words=11,
                time_bonus=float(i * 5),
                final_score=100 + (i * 10),
                completion_time=100 + (i * 10)
            )
    
    def test_leaderboard_sorted_by_score_descending(self):
        """Test that leaderboard is sorted by score descending"""
        response = self.client.get('/api/crossword/leaderboard')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        leaderboard = data['leaderboard']
        
        # Verify scores are in descending order
        for i in range(len(leaderboard) - 1):
            self.assertGreaterEqual(
                leaderboard[i]['score'],
                leaderboard[i + 1]['score']
            )
    
    def test_leaderboard_rank_assignment(self):
        """Test that ranks are assigned correctly"""
        response = self.client.get('/api/crossword/leaderboard')
        data = json.loads(response.content)
        leaderboard = data['leaderboard']
        
        # Check ranks are sequential
        for i, entry in enumerate(leaderboard):
            self.assertEqual(entry['rank'], i + 1)


class TokenExpirationTest(TestCase):
    """Test token expiration and validation"""
    
    def setUp(self):
        self.database = 'student'
        self.client = Client()
        
        self.user = AppUser.objects.using(self.database).create(
            team_no=99,
            username='tokentest',
            email='token@test.com',
            password_salt_b64='',
            password_hash_b64='',
            password_iterations=100000
        )
        
        self.member = AppUserMember.objects.using(self.database).create(
            user=self.user,
            name='Token Tester',
            email='token@test.com',
            phone='1234567890'
        )
    
    def test_expired_token_rejected(self):
        """Test that expired tokens are rejected"""
        # Create expired token
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        AuthSession.objects.using(self.database).create(
            user=self.user,
            member=self.member,
            token_hash=token_hash,
            expires_at=timezone.now() - timedelta(hours=1)  # Expired
        )
        
        # Try to use expired token
        response = self.client.get(
            '/api/me',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.content)
        self.assertIn('Invalid', data['error'])
