#!/usr/bin/env python
import os
import sys
import django
import base64
import hashlib

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connections

# Query the database
student_conn = connections['student']
with student_conn.cursor() as cursor:
    # Get all members
    cursor.execute("""
        SELECT m.id, m.name, m.email, u.id, u.username, u.team_no, 
               u.password_hash_b64, u.password_salt_b64, u.password_iterations
        FROM hackathon_appusermember m
        INNER JOIN hackathon_appuser u ON m.user_id = u.id
        ORDER BY u.team_no, m.name
    """)
    
    results = cursor.fetchall()
    print(f"\n{'='*80}")
    print(f"ALL TEAM MEMBERS IN DATABASE")
    print(f"{'='*80}\n")
    
    for row in results:
        member_id, member_name, member_email, user_id, user_username, team_no, \
        pass_hash_b64, pass_salt_b64, pass_iterations = row
        
        print(f"Team: {team_no}")
        print(f"  Member: {member_name}")
        print(f"  Email: {member_email}")
        print(f"  Username: {user_username}")
        print(f"  Password Hash present: {bool(pass_hash_b64)}")
        print(f"  Password Salt present: {bool(pass_salt_b64)}")
        print(f"  Iterations: {pass_iterations}")
        print()
    
    # Test password verification for team18
    print(f"\n{'='*80}")
    print(f"TEST PASSWORD FOR TEAM 18 (reddykpkr8@gmail.com)")
    print(f"{'='*80}\n")
    
    cursor.execute("""
        SELECT u.id, u.username, u.team_no, 
               u.password_hash_b64, u.password_salt_b64, u.password_iterations
        FROM hackathon_appuser u
        INNER JOIN hackathon_appusermember m ON u.id = m.user_id
        WHERE m.email = 'reddykpkr8@gmail.com'
    """)
    
    result = cursor.fetchone()
    if result:
        user_id, user_username, team_no, pass_hash_b64, pass_salt_b64, pass_iterations = result
        
        print(f"Found user: {user_username} (Team {team_no})")
        print(f"Hash (base64): {pass_hash_b64[:50]}...")
        print(f"Salt (base64): {pass_salt_b64[:50]}...")
        print(f"Iterations: {pass_iterations}")
        
        # Try to verify with password "Team@018"
        password = "Team@018"
        try:
            salt = base64.b64decode(pass_salt_b64)
            stored_hash = base64.b64decode(pass_hash_b64)
            
            password_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt,
                pass_iterations or 100000
            )
            
            print(f"\nPassword: {password}")
            print(f"Generated hash matches: {password_hash == stored_hash}")
            print(f"Generated hash (hex): {password_hash.hex()[:50]}...")
            print(f"Stored hash (hex): {stored_hash.hex()[:50]}...")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("User not found!")
