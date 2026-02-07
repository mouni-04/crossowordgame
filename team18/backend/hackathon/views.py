import json
import os
import hashlib
import base64
import secrets
from datetime import timedelta
from django.http import JsonResponse
from django.views import View
from django.db import connection, connections, models
from django.utils import timezone
from .models import AppUser, AppUserMember, AuthSession, GameSession, CrosswordGrid, CrosswordClue, PlayerScore
from .game_logic import CrosswordValidator, CrosswordScorer, GameStateManager

class HealthView(View):
    def get(self, request):
        return JsonResponse({'status': 'ok'})

class DebugUserView(View):
    def get(self, request):
        """Debug endpoint to check user data"""
        try:
            user = AppUser.objects.using('student').get(team_no=18)
            members = AppUserMember.objects.using('student').filter(user=user)

            return JsonResponse({
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'team_no': user.team_no,
                    'is_active': user.is_active,
                    'password_iterations': user.password_iterations,
                },
                'members': [
                    {'id': m.id, 'name': m.name, 'email': m.email, 'phone': m.phone}
                    for m in members
                ]
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

class ApiLoginView(View):
    def post(self, request):
        try:
            body = json.loads(request.body)
            username = body.get('username', '').strip()
            password = body.get('password', '').strip()

            if not username or not password:
                return JsonResponse({'error': 'Username and password required'}, status=400)

            student_conn = connections['student']
            with student_conn.cursor() as cursor:
                # DEBUG: Show all members with this email
                cursor.execute("""
                    SELECT m.id, m.name, m.email, u.id, u.username, u.team_no
                    FROM hackathon_appusermember m
                    INNER JOIN hackathon_appuser u ON m.user_id = u.id
                    WHERE m.email = %s
                """, [username])
                
                all_results = cursor.fetchall()
                print(f"\n=== DEBUG LOGIN ===")
                print(f"Email search: '{username}'")
                print(f"Found {len(all_results)} results:")
                for r in all_results:
                    print(f"  - Member: {r[1]}, Email: {r[2]}, Team: {r[5]}")
                
                # Now get the FIRST result only
                if not all_results:
                    print(f"✗ No member found with email: {username}")
                    return JsonResponse({'error': 'Invalid credentials'}, status=401)
                
                # Take FIRST result
                member_id, member_name, member_email, user_id, user_username, team_no = all_results[0]
                print(f"✓ Using first result: Team={team_no}, Member={member_name}")
                
                # Now fetch full user data
                cursor.execute("""
                    SELECT id, username, email, team_no, is_active, 
                           password_hash_b64, password_salt_b64, password_iterations
                    FROM hackathon_appuser
                    WHERE id = %s
                """, [user_id])
                
                user_result = cursor.fetchone()
                if not user_result:
                    return JsonResponse({'error': 'User not found'}, status=401)
                
                user_id, user_username, user_email, team_no, is_active, \
                pass_hash_b64, pass_salt_b64, pass_iterations = user_result
                
                print(f"✓ User data: ID={user_id}, Team={team_no}, Active={is_active}")
                
                if not is_active:
                    return JsonResponse({'error': 'User account inactive'}, status=401)
                
                # Verify password
                try:
                    if pass_hash_b64 and pass_salt_b64:
                        salt = base64.b64decode(pass_salt_b64)
                        stored_hash = base64.b64decode(pass_hash_b64)
                        
                        password_hash = hashlib.pbkdf2_hmac(
                            'sha256',
                            password.encode('utf-8'),
                            salt,
                            pass_iterations or 100000
                        )
                        
                        if password_hash != stored_hash:
                            print(f"✗ Password mismatch")
                            return JsonResponse({'error': 'Invalid credentials'}, status=401)
                        print(f"✓ Password verified!")
                except Exception as e:
                    print(f"✗ Password verification error: {e}")
                    import traceback
                    traceback.print_exc()
                    return JsonResponse({'error': 'Authentication failed'}, status=500)
                
                # Create auth session
                token = secrets.token_urlsafe(32)
                token_hash = hashlib.sha256(token.encode()).hexdigest()
                expires_at = timezone.now() + timedelta(hours=24)
                
                try:
                    cursor.execute("""
                        INSERT INTO hackathon_authsession 
                        (user_id, member_id, token_hash, expires_at, created_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """, [user_id, member_id, token_hash, expires_at, timezone.now()])
                    student_conn.commit()
                    print(f"✓ Auth session created successfully")
                except Exception as e:
                    print(f"✗ Error creating auth session: {e}")
                    import traceback
                    traceback.print_exc()
                    return JsonResponse({'error': 'Session creation failed'}, status=500)
                
                print(f"✓ LOGIN SUCCESS: Token created")
                return JsonResponse({
                    'token': token,
                    'expires_at': expires_at.isoformat(),
                    'user': {'id': user_id, 'username': user_username, 'team_no': team_no},
                    'member': {'id': member_id, 'name': member_name, 'email': member_email, 'phone': ''}
                })
        
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request body'}, status=400)
        except Exception as e:
            print(f"Login error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': 'Login failed'}, status=500)

class ApiMeView(View):
    def get(self, request):
        try:
            # Get token from Authorization header
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Missing or invalid authorization token'}, status=401)

            token = auth_header[7:]  # Remove 'Bearer ' prefix
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            student_conn = connections['student']
            with student_conn.cursor() as cursor:
                # Get auth session and join with user and member data using RAW SQL
                cursor.execute("""
                    SELECT u.id, u.username, u.email, u.team_no,
                           m.id, m.name, m.email, m.phone
                    FROM hackathon_authsession a
                    INNER JOIN hackathon_appuser u ON a.user_id = u.id
                    LEFT JOIN hackathon_appusermember m ON a.member_id = m.id
                    WHERE a.token_hash = %s AND a.expires_at > NOW()
                """, [token_hash])
                
                result = cursor.fetchone()
                
                if not result:
                    print(f"✗ Invalid or expired token")
                    return JsonResponse({'error': 'Invalid or expired token'}, status=401)
                
                user_id, user_username, user_email, team_no, \
                member_id, member_name, member_email, member_phone = result
                
                print(f"✓ ApiMe: User {user_username} (Team {team_no}), Member {member_name}")
                
                return JsonResponse({
                    'user': {'id': user_id, 'username': user_username, 'team_no': team_no},
                    'member': {'id': member_id, 'name': member_name, 'email': member_email, 'phone': member_phone or ''}
                })
        except Exception as e:
            print(f"ApiMe error: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': 'Failed to get user info'}, status=500)
        except Exception as e:
            print(f"ApiMe error: {e}")
            return JsonResponse({'error': 'Failed to get user info'}, status=500)

class ApiLogoutView(View):
    def post(self, request):
        return JsonResponse({'ok': True})

class ApiOtpRequestView(View):
    def post(self, request):
        return JsonResponse({'challenge_id': 1, 'expires_at': '2024-12-31T23:59:59Z'})

class ApiOtpVerifyView(View):
    def post(self, request):
        return JsonResponse({
            'token': 'dummy-token',
            'expires_at': '2024-12-31T23:59:59Z',
            'user': {'id': 1, 'username': 'team18'}
        })

class CrosswordGridListView(View):
    def get(self, request):
        try:
            # Use student database connection
            student_conn = connections['student']
            with student_conn.cursor() as cursor:
                cursor.execute("SELECT id, name, grid_data FROM hackathon_crosswordgrid WHERE is_active = 1")
                grids = cursor.fetchall()

                if not grids:
                    return JsonResponse({'grids': []})

                grid_list = []
                for grid in grids:
                    grid_id, name, grid_data = grid

                    cursor.execute("""
                        SELECT number, direction, clue_text, answer, start_row, start_col, length
                        FROM hackathon_crosswordclue WHERE grid_id = %s ORDER BY number, direction
                    """, [grid_id])
                    clues = cursor.fetchall()

                    across_clues = []
                    down_clues = []

                    for clue in clues:
                        number, direction, clue_text, answer, start_row, start_col, length = clue
                        clue_data = {
                            'number': number,
                            'text': clue_text,
                            'answer': answer,
                            'row': start_row,
                            'col': start_col,
                            'length': length
                        }

                        if direction == 'across':
                            across_clues.append(clue_data)
                        else:
                            down_clues.append(clue_data)

                    try:
                        parsed_grid_data = json.loads(grid_data) if grid_data else {}
                    except:
                        parsed_grid_data = {}

                    grid_list.append({
                        'id': grid_id,
                        'name': name,
                        'grid_data': parsed_grid_data,
                        'clues': {
                            'across': across_clues,
                            'down': down_clues
                        }
                    })

                print(f"Loaded {len(grid_list)} grids from student database")
                return JsonResponse({'grids': grid_list})

        except Exception as e:
            print(f"Student database error: {e}")
            # Fallback to hardcoded sample data when database is unavailable
            return self.get_fallback_grids()

    def get_fallback_grids(self):
        """Return hardcoded sample crossword grids when database is unavailable"""
        sample_grid = {
            'id': 1,
            'name': 'Sample Crossword',
            'grid_data': {
                "0_0": {"blocked": True}, "0_1": {"blocked": True}, "0_2": {"number": 1}, "0_3": {}, "0_4": {}, "0_5": {}, "0_6": {"blocked": True}, "0_7": {"blocked": True}, "0_8": {"blocked": True},
                "1_0": {"blocked": True}, "1_1": {"number": 2}, "1_2": {}, "1_3": {}, "1_4": {}, "1_5": {}, "1_6": {}, "1_7": {"blocked": True}, "1_8": {"blocked": True},
                "2_0": {"number": 3}, "2_1": {}, "2_2": {}, "2_3": {}, "2_4": {}, "2_5": {}, "2_6": {}, "2_7": {}, "2_8": {"number": 4},
                "3_0": {}, "3_1": {}, "3_2": {}, "3_3": {"blocked": True}, "3_4": {}, "3_5": {}, "3_6": {}, "3_7": {}, "3_8": {},
                "4_0": {}, "4_1": {}, "4_2": {"number": 5}, "4_3": {}, "4_4": {}, "4_5": {}, "4_6": {"blocked": True}, "4_7": {}, "4_8": {},
                "5_0": {}, "5_1": {}, "5_2": {}, "5_3": {}, "5_4": {}, "5_5": {"blocked": True}, "5_6": {}, "5_7": {}, "5_8": {},
                "6_0": {"number": 6}, "6_1": {}, "6_2": {}, "6_3": {}, "6_4": {}, "6_5": {}, "6_6": {}, "6_7": {}, "6_8": {},
                "7_0": {"blocked": True}, "7_1": {"blocked": True}, "7_2": {}, "7_3": {}, "7_4": {}, "7_5": {}, "7_6": {}, "7_7": {"number": 7}, "7_8": {"blocked": True},
                "8_0": {"blocked": True}, "8_1": {"blocked": True}, "8_2": {"blocked": True}, "8_3": {}, "8_4": {}, "8_5": {}, "8_6": {"blocked": True}, "8_7": {"blocked": True}, "8_8": {"blocked": True}
            },
            'clues': {
                'across': [
                    {'number': 1, 'text': 'Feline pet', 'answer': 'CAT', 'row': 0, 'col': 2, 'length': 3},
                    {'number': 2, 'text': 'Large body of water', 'answer': 'OCEAN', 'row': 1, 'col': 1, 'length': 5},
                    {'number': 3, 'text': 'Programming language', 'answer': 'PYTHON', 'row': 2, 'col': 0, 'length': 6},
                    {'number': 5, 'text': 'Musical instrument', 'answer': 'PIANO', 'row': 4, 'col': 2, 'length': 5},
                    {'number': 6, 'text': 'Computer input device', 'answer': 'KEYBOARD', 'row': 6, 'col': 0, 'length': 8},
                    {'number': 7, 'text': 'Canine pet', 'answer': 'DOG', 'row': 7, 'col': 2, 'length': 3}
                ],
                'down': [
                    {'number': 1, 'text': 'Vehicle fuel', 'answer': 'COAL', 'row': 0, 'col': 2, 'length': 4},
                    {'number': 2, 'text': 'Breakfast food', 'answer': 'OATMEAL', 'row': 1, 'col': 1, 'length': 7},
                    {'number': 4, 'text': 'Flying insect', 'answer': 'BEE', 'row': 2, 'col': 8, 'length': 3},
                    {'number': 5, 'text': 'Frozen water', 'answer': 'ICE', 'row': 4, 'col': 2, 'length': 3}
                ]
            }
        }

        print("Using fallback sample crossword data")
        return JsonResponse({'grids': [sample_grid]})


class GameStartView(View):
    """Start a new crossword game session"""

    def post(self, request):
        try:
            # Authenticate user
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Missing or invalid authorization token'}, status=401)

            token = auth_header[7:]
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            auth_session = AuthSession.objects.using('student').filter(
                token_hash=token_hash
            ).first()

            if not auth_session or not auth_session.is_valid():
                return JsonResponse({'error': 'Invalid or expired token'}, status=401)

            user = auth_session.user
            member = auth_session.member

            # Parse request body
            body = json.loads(request.body)
            grid_id = body.get('grid_id')
            time_limit = body.get('time_limit', 1800)  # 30 minutes default

            if not grid_id:
                return JsonResponse({'error': 'Grid ID required'}, status=400)

            # Get grid
            grid = CrosswordGrid.objects.using('student').get(id=grid_id)

            # Create game session
            game_session = GameSession.objects.using('student').create(
                user=user,
                member=member,
                grid=grid,
                time_limit=time_limit,
                current_answers={},
                pencil_marks={},
                completed_words=[]
            )

            # Get clues
            clues = CrosswordClue.objects.using('student').filter(grid=grid).order_by('number', 'direction')

            across_clues = []
            down_clues = []

            for clue in clues:
                clue_data = {
                    'number': clue.number,
                    'text': clue.clue_text,
                    'length': clue.length,
                    'row': clue.start_row,
                    'col': clue.start_col,
                    'answer': clue.answer
                }

                if clue.direction == 'across':
                    across_clues.append(clue_data)
                else:
                    down_clues.append(clue_data)

            # Parse grid data
            try:
                grid_data = json.loads(grid.grid_data) if grid.grid_data else {'size': 9}
            except:
                grid_data = {'size': 9}

            black_boxes = grid_data.get('black_boxes', [])

            return JsonResponse({
                'session_id': game_session.id,
                'grid': {
                    'id': grid.id,
                    'name': grid.name,
                    'size': grid_data.get('size', 9),
                    'black_boxes': black_boxes
                },
                'clues': {
                    'across': across_clues,
                    'down': down_clues
                },
                'time_limit': time_limit,
                'start_time': game_session.start_time.isoformat()
            })

        except CrosswordGrid.DoesNotExist:
            return JsonResponse({'error': 'Grid not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request body'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class GameUpdateView(View):
    """Update game state - record cell entries"""

    def post(self, request):
        try:
            # Authenticate
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Unauthorized'}, status=401)

            token = auth_header[7:]
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            auth_session = AuthSession.objects.using('student').filter(
                token_hash=token_hash
            ).first()

            if not auth_session or not auth_session.is_valid():
                return JsonResponse({'error': 'Invalid token'}, status=401)

            body = json.loads(request.body)
            session_id = body.get('session_id')
            row = body.get('row')
            col = body.get('col')
            letter = body.get('letter', '')
            is_pencil = body.get('is_pencil', False)

            # Get game session
            game_session = GameSession.objects.using('student').get(
                id=session_id,
                user=auth_session.user
            )

            if game_session.is_completed:
                return JsonResponse({'error': 'Game already completed'}, status=400)

            # Check time
            if game_session.is_time_up:
                game_session.is_completed = True
                game_session.end_time = timezone.now()
                game_session.save(using='student')
                return JsonResponse({'error': 'Time expired'}, status=400)

            # Update answers
            key = f"{row},{col}"

            if is_pencil:
                if key not in game_session.pencil_marks:
                    game_session.pencil_marks[key] = []

                if letter and letter not in game_session.pencil_marks[key]:
                    game_session.pencil_marks[key].append(letter.upper())
                elif letter == '':
                    game_session.pencil_marks[key] = []
            else:
                # Clear pencil marks for this cell
                if key in game_session.pencil_marks:
                    del game_session.pencil_marks[key]

                game_session.current_answers[key] = letter.upper() if letter else ''

            game_session.save(using='student')

            return JsonResponse({
                'success': True,
                'time_remaining': int(game_session.time_remaining)
            })

        except GameSession.DoesNotExist:
            return JsonResponse({'error': 'Session not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request'}, status=400)
        except Exception as e:
            print(f"Game update error: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class GameValidateView(View):
    """Validate user's answers against correct answers"""

    def post(self, request):
        try:
            # Authenticate
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Unauthorized'}, status=401)

            token = auth_header[7:]
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            auth_session = AuthSession.objects.using('student').filter(
                token_hash=token_hash
            ).first()

            if not auth_session or not auth_session.is_valid():
                return JsonResponse({'error': 'Invalid token'}, status=401)

            body = json.loads(request.body)
            session_id = body.get('session_id')
            number = body.get('number')  # Clue number
            direction = body.get('direction')  # 'across' or 'down'

            # Get game session
            game_session = GameSession.objects.using('student').get(
                id=session_id,
                user=auth_session.user
            )

            # Get clue
            clue = CrosswordClue.objects.using('student').get(
                grid=game_session.grid,
                number=number,
                direction=direction
            )

            # Build user's word from grid
            user_word = ''
            for i in range(clue.length):
                if direction == 'across':
                    key = f"{clue.start_row},{clue.start_col + i}"
                else:
                    key = f"{clue.start_row + i},{clue.start_col}"

                letter = game_session.current_answers.get(key, '')
                user_word += letter

            # Validate
            is_correct = user_word.upper() == clue.answer.upper()

            # Track in session
            word_key = f"{number},{direction}"
            if is_correct and word_key not in game_session.completed_words:
                game_session.completed_words.append(word_key)
                game_session.save(using='student')

            return JsonResponse({
                'is_correct': is_correct,
                'answer': clue.answer if is_correct else None,
                'user_answer': user_word
            })

        except GameSession.DoesNotExist:
            return JsonResponse({'error': 'Session not found'}, status=404)
        except CrosswordClue.DoesNotExist:
            return JsonResponse({'error': 'Clue not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request'}, status=400)
        except Exception as e:
            print(f"Game validate error: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class GameCompleteView(View):
    """Complete game session and calculate final score"""

    def post(self, request):
        try:
            # Authenticate
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Unauthorized'}, status=401)

            token = auth_header[7:]
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            auth_session = AuthSession.objects.using('student').filter(
                token_hash=token_hash
            ).first()

            if not auth_session or not auth_session.is_valid():
                return JsonResponse({'error': 'Invalid token'}, status=401)

            body = json.loads(request.body)
            session_id = body.get('session_id')

            # Get game session
            game_session = GameSession.objects.using('student').get(
                id=session_id,
                user=auth_session.user
            )

            if game_session.is_completed:
                return JsonResponse({'error': 'Game already completed'}, status=400)

            # Mark as completed
            game_session.is_completed = True
            game_session.end_time = timezone.now()

            # Calculate score
            words_correct = len(game_session.completed_words)
            time_remaining = max(0, game_session.time_remaining)

            score = CrosswordScorer.calculate_score(words_correct, time_remaining)
            game_session.score = score
            game_session.save(using='student')

            # Create player score record
            all_clues = CrosswordClue.objects.using('student').filter(
                grid=game_session.grid
            ).count()

            PlayerScore.objects.using('student').create(
                user=auth_session.user,
                member=auth_session.member,
                session=game_session,
                words_completed=words_correct,
                total_words=all_clues,
                time_bonus=time_remaining * CrosswordScorer.POINTS_PER_SECOND,
                final_score=score,
                completion_time=int((game_session.end_time - game_session.start_time).total_seconds())
            )

            return JsonResponse({
                'is_completed': True,
                'final_score': score,
                'words_correct': words_correct,
                'total_words': all_clues,
                'time_bonus': time_remaining * CrosswordScorer.POINTS_PER_SECOND,
                'completion_time': int((game_session.end_time - game_session.start_time).total_seconds())
            })

        except GameSession.DoesNotExist:
            return JsonResponse({'error': 'Session not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request'}, status=400)
        except Exception as e:
            print(f"Game complete error: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class GameStateView(View):
    """Get current game state"""

    def get(self, request):
        try:
            # Authenticate
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if not auth_header.startswith('Bearer '):
                return JsonResponse({'error': 'Unauthorized'}, status=401)

            token = auth_header[7:]
            token_hash = hashlib.sha256(token.encode()).hexdigest()

            auth_session = AuthSession.objects.using('student').filter(
                token_hash=token_hash
            ).first()

            if not auth_session or not auth_session.is_valid():
                return JsonResponse({'error': 'Invalid token'}, status=401)

            session_id = request.GET.get('session_id')

            # Get game session
            game_session = GameSession.objects.using('student').get(
                id=session_id,
                user=auth_session.user
            )

            return JsonResponse({
                'session_id': game_session.id,
                'current_answers': game_session.current_answers,
                'pencil_marks': game_session.pencil_marks,
                'completed_words': game_session.completed_words,
                'time_remaining': int(game_session.time_remaining),
                'is_completed': game_session.is_completed,
                'is_time_up': game_session.is_time_up,
                'current_score': game_session.score
            })

        except GameSession.DoesNotExist:
            return JsonResponse({'error': 'Session not found'}, status=404)
        except Exception as e:
            print(f"Game state error: {e}")
            return JsonResponse({'error': str(e)}, status=500)


class LeaderboardView(View):
    """Get leaderboard of top scores"""

    def get(self, request):
        try:
            # Parameters
            limit = min(int(request.GET.get('limit', 100)), 500)  # Max 500 entries
            show_all = request.GET.get('all', 'false').lower() == 'true'
            filter_type = request.GET.get('filter', 'best')  # 'best', 'latest', or 'all'
            
            if show_all or filter_type == 'all':
                # Return every PlayerScore entry (all attempts)
                scores = PlayerScore.objects.using('student').select_related(
                    'user', 'member'
                ).order_by('-final_score', '-created_at')[:limit]

                leaderboard = []
                for i, score in enumerate(scores, 1):
                    leaderboard.append({
                        'rank': i,
                        'player_id': score.member.id,
                        'player_name': score.member.name,
                        'player_email': score.member.email,
                        'team_no': score.user.team_no,
                        'score': float(score.final_score),
                        'words_completed': score.words_completed,
                        'total_words': score.total_words,
                        'completion_time': score.completion_time,
                        'time_bonus': float(score.time_bonus),
                        'completed_at': score.created_at.isoformat(),
                        'is_latest': False
                    })

                return JsonResponse({
                    'leaderboard': leaderboard,
                    'total_entries': len(leaderboard),
                    'type': 'all_scores'
                })

            elif filter_type == 'latest':
                # Return latest score per member (most recent attempt)
                latest_scores = PlayerScore.objects.using('student').select_related(
                    'user', 'member'
                ).distinct('member_id').order_by('member_id', '-created_at')
                
                # Now order by score
                latest_scores = list(latest_scores)
                latest_scores.sort(key=lambda x: x.final_score, reverse=True)
                latest_scores = latest_scores[:limit]

                leaderboard = []
                for i, score in enumerate(latest_scores, 1):
                    leaderboard.append({
                        'rank': i,
                        'player_id': score.member.id,
                        'player_name': score.member.name,
                        'player_email': score.member.email,
                        'team_no': score.user.team_no,
                        'score': float(score.final_score),
                        'words_completed': score.words_completed,
                        'total_words': score.total_words,
                        'completion_time': score.completion_time,
                        'time_bonus': float(score.time_bonus),
                        'completed_at': score.created_at.isoformat(),
                        'is_latest': True
                    })

                return JsonResponse({
                    'leaderboard': leaderboard,
                    'total_entries': len(leaderboard),
                    'type': 'latest_scores'
                })

            else:
                # Default: Return best score per member (highest score)
                qs = PlayerScore.objects.using('student').values(
                    'member_id', 'member__name', 'member__email', 'user__team_no'
                ).annotate(
                    best_score=models.Max('final_score'),
                    words_completed=models.Max('words_completed'),
                    total_words=models.Max('total_words'),
                    best_completion_time=models.Min('completion_time'),
                    total_time_bonus=models.Avg('time_bonus'),
                    latest_created=models.Max('created_at'),
                    attempts=models.Count('id')
                ).order_by('-best_score')[:limit]

                leaderboard = []
                for i, row in enumerate(qs, 1):
                    leaderboard.append({
                        'rank': i,
                        'player_id': row.get('member_id'),
                        'player_name': row.get('member__name'),
                        'player_email': row.get('member__email'),
                        'team_no': row.get('user__team_no'),
                        'score': float(row.get('best_score')) if row.get('best_score') else 0,
                        'words_completed': row.get('words_completed'),
                        'total_words': row.get('total_words'),
                        'completion_time': row.get('best_completion_time'),
                        'time_bonus': float(row.get('total_time_bonus')) if row.get('total_time_bonus') else 0,
                        'completed_at': row.get('latest_created').isoformat() if row.get('latest_created') else None,
                        'attempts': row.get('attempts', 1)
                    })

                return JsonResponse({
                    'leaderboard': leaderboard,
                    'total_entries': len(leaderboard),
                    'type': 'best_scores'
                })

        except Exception as e:
            print(f"Leaderboard error: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)


class PlayerStatsView(View):
    """Get statistics for a specific player"""

    def get(self, request, player_id=None):
        try:
            # Get player ID from URL or query params
            if not player_id:
                player_id = request.GET.get('player_id')
            
            if not player_id:
                return JsonResponse({'error': 'player_id required'}, status=400)

            # Get player stats
            player = AppUserMember.objects.using('student').get(id=player_id)
            
            # Get all scores for this player
            scores = PlayerScore.objects.using('student').filter(
                member=player
            ).select_related('user', 'session').order_by('-final_score')
            
            if not scores.exists():
                return JsonResponse({
                    'player_id': player.id,
                    'player_name': player.name,
                    'player_email': player.email,
                    'stats': {
                        'total_games': 0,
                        'best_score': 0,
                        'average_score': 0,
                        'total_words_completed': 0,
                        'accuracy': 0,
                        'best_time': None,
                        'average_time': None
                    },
                    'games': []
                })
            
            # Calculate stats
            total_games = scores.count()
            best_score = scores.first().final_score
            average_score = sum(s.final_score for s in scores) / total_games
            total_words = sum(s.words_completed for s in scores)
            total_words_possible = sum(s.total_words for s in scores)
            accuracy = (total_words / total_words_possible * 100) if total_words_possible > 0 else 0
            
            completion_times = [s.completion_time for s in scores if s.completion_time]
            best_time = min(completion_times) if completion_times else None
            avg_time = sum(completion_times) / len(completion_times) if completion_times else None
            
            # Format games list
            games = []
            for score in scores:
                games.append({
                    'score': float(score.final_score),
                    'words_completed': score.words_completed,
                    'total_words': score.total_words,
                    'completion_time': score.completion_time,
                    'time_bonus': float(score.time_bonus),
                    'completed_at': score.created_at.isoformat(),
                    'grid_name': score.session.grid.name if score.session else None
                })
            
            return JsonResponse({
                'player_id': player.id,
                'player_name': player.name,
                'player_email': player.email,
                'stats': {
                    'total_games': total_games,
                    'best_score': float(best_score),
                    'average_score': float(average_score),
                    'total_words_completed': total_words,
                    'accuracy': round(accuracy, 2),
                    'best_time': best_time,
                    'average_time': round(avg_time) if avg_time else None
                },
                'games': games
            })

        except AppUserMember.DoesNotExist:
            return JsonResponse({'error': 'Player not found'}, status=404)
        except Exception as e:
            print(f"Player stats error: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
