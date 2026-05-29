import json, os, hashlib, uuid
from datetime import datetime

USERS_FILE = 'data/users.json'

def _load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE) as f:
            return json.load(f)
    return {}

def _save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def _hash(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

class AuthManager:
    def __init__(self):
        os.makedirs('data', exist_ok=True)
        self._seed_demo_users()

    def _seed_demo_users(self):
        users = _load_users()
        if 'demo' not in users:
            users['demo'] = {
                'username': 'demo',
                'password': _hash('demo123'),
                'email': 'demo@games.io',
                'avatar': 'D',
                'joined': datetime.now().isoformat(),
            }
            _save_users(users)

    def login(self, username, password):
        users = _load_users()
        user  = users.get(username)
        if user and user['password'] == _hash(password):
            return {'username': user['username'], 'email': user['email'], 'avatar': user['avatar']}
        return None

    def register(self, username, password, email):
        if not username or not password or not email:
            return {'success': False, 'message': 'All fields are required'}
        users = _load_users()
        if username in users:
            return {'success': False, 'message': 'Username already taken'}
        users[username] = {
            'username': username,
            'password': _hash(password),
            'email': email,
            'avatar': username[0].upper(),
            'joined': datetime.now().isoformat(),
        }
        _save_users(users)
        return {'success': True, 'message': 'Account created! Please log in.'}
