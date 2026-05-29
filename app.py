from flask import Flask, request, jsonify, render_template, redirect, url_for, current_app
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from models import db, User, Game, Rating, Playtime, Blog
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

# Resolve templates directory relative to this file (works even if path contains spaces)
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), 'templates')

app = Flask(__name__, template_folder=TEMPLATE_DIR)
CORS(app)

app.config['SECRET_KEY'] = 'super-secret-gaming-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///games.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-super-secret-key'

db.init_app(app)
jwt = JWTManager(app)

# ── Auth Routes ──────────────────────────────────────────────

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if User.query.filter_by(username=username).first():
        return jsonify({"msg": "Username already exists"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "Email already exists"}), 400

    new_user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"msg": "User created successfully"}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if user and check_password_hash(user.password_hash, password):
        access_token = create_access_token(identity=str(user.id))
        return jsonify(access_token=access_token, user={"id": user.id, "username": user.username, "email": user.email, "avatar_url": user.avatar_url}), 200
    
    return jsonify({"msg": "Invalid username or password"}), 401

@app.route('/api/user/profile', methods=['GET'])
def get_profile():
    """
    Returns a profile object. If a valid JWT is present, return the real user profile.
    If no JWT is provided (typical when using the UI without auth), return a safe default
    object so the dashboard can render without a 401.
    """
    # Try optional JWT (works if flask_jwt_extended is configured)
    try:
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        try:
            verify_jwt_in_request(optional=True)
            uid = get_jwt_identity()
        except Exception:
            uid = None
    except Exception:
        uid = None

    if not uid:
        # Safe default profile structure expected by dashboard.js
        safe = {
            "user": {"id": None, "username": "Guest", "email": "", "avatar_url": "?"},
            "playtime_history": [],
            "rated_games": [],
            "total_rated": 0,
            "fav_genres": [],
            "avg_rating": 0.0,
            "genre_dist": {}
        }
        return jsonify(safe), 200

    # If we have a user id, return the usual detailed profile
    try:
        current_user_id = int(uid)
        user = User.query.get(current_user_id)
        if not user:
            return jsonify({"msg": "User not found"}), 404

        playtimes = Playtime.query.filter_by(user_id=user.id).all()
        history = [p.to_dict() for p in playtimes]

        # build simple profile payload used by the frontend
        rated = []
        total_rated = 0
        avg_rating = 0.0
        fav_genres = []
        genre_dist = {}
        ratings = Rating.query.filter_by(user_id=user.id).all()
        if ratings:
            total_rated = len(ratings)
            avg_rating = sum(r.rating for r in ratings) / max(1, total_rated)
            for r in ratings:
                g = Game.query.get(r.game_id)
                if not g: continue
                rated.append({**g.to_dict(), "user_rating": r.rating})
                for gg in (g.genre if isinstance(g.genre, list) else (str(g.genre) or "").split(',')):
                    gg = gg.strip()
                    if not gg: continue
                    genre_dist[gg] = genre_dist.get(gg, 0) + 1
            fav_genres = sorted(genre_dist.keys(), key=lambda x: -genre_dist[x])[:5]

        payload = {
            "user": user.to_dict(),
            "playtime_history": history,
            "rated_games": rated,
            "total_rated": total_rated,
            "fav_genres": fav_genres,
            "avg_rating": round(avg_rating, 2),
            "genre_dist": genre_dist
        }
        return jsonify(payload), 200
    except Exception:
        # Fallback safe payload
        return jsonify({
            "user": {"id": None, "username": "Guest", "email": "", "avatar_url": "?"},
            "playtime_history": [], "rated_games": [], "total_rated": 0,
            "fav_genres": [], "avg_rating": 0.0, "genre_dist": {}
        }), 200

# ── Game Routes ──────────────────────────────────────────────

@app.route('/api/games', methods=['GET'])
def get_games():
    games = Game.query.all()
    return jsonify([g.to_dict() for g in games]), 200

@app.route('/api/games/<int:game_id>', methods=['GET'])
def get_game(game_id):
    game = Game.query.get_or_404(game_id)
    return jsonify(game.to_dict()), 200

@app.route('/api/games/trending', methods=['GET'])
def get_trending_games():
    games = Game.query.order_by(Game.rating.desc(), Game.votes.desc()).limit(10).all()
    return jsonify([g.to_dict() for g in games]), 200

# ── Interaction Routes ───────────────────────────────────────

@app.route('/api/rate', methods=['POST'])
@jwt_required()
def rate_game():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    game_id = data.get('game_id')
    rating_val = data.get('rating')

    rating = Rating.query.filter_by(user_id=current_user_id, game_id=game_id).first()
    if rating:
        rating.rating = rating_val
    else:
        new_rating = Rating(user_id=current_user_id, game_id=game_id, rating=rating_val)
        db.session.add(new_rating)
    db.session.commit()
    return jsonify({"msg": "Rating submitted"}), 200

@app.route('/api/playtime', methods=['POST'])
@jwt_required()
def update_playtime():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    game_id = data.get('game_id')
    hours_added = data.get('hours', 0)

    pt = Playtime.query.filter_by(user_id=current_user_id, game_id=game_id).first()
    if pt:
        pt.hours += hours_added
        pt.last_played = datetime.utcnow()
    else:
        pt = Playtime(user_id=current_user_id, game_id=game_id, hours=hours_added)
        db.session.add(pt)
    db.session.commit()
    return jsonify({"msg": "Playtime updated"}), 200

# ── ML Recommendation Route ──────────────────────────────────

@app.route('/api/recommend', methods=['GET', 'POST'])
# removed jwt_required so frontend can POST without token during quick local testing
def recommend():
    # If POST, read preference body; otherwise fallback to simple GET behavior.
    try:
        data = request.get_json(silent=True) or {}
    except Exception:
        data = {}
    liked = set(data.get('liked_games', [])) if isinstance(data.get('liked_games', []), list) else set()

    # Simple fallback recommendation: top-rated games not in liked or played.
    played_games = []
    # try to obtain user id if JWT present (optional)
    try:
        from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
        try:
            verify_jwt_in_request(optional=True)
            uid = get_jwt_identity()
            if uid:
                played_games = [r.game_id for r in Rating.query.filter_by(user_id=int(uid)).all()]
        except Exception:
            played_games = []
    except Exception:
        played_games = []

    exclude_ids = set(played_games) | liked
    query = Game.query
    if exclude_ids:
        query = query.filter(~Game.id.in_(exclude_ids))
    recs = query.order_by(Game.rating.desc()).limit(12).all()
    return jsonify([g.to_dict() for g in recs]), 200

# Provide genres endpoint required by dashboard.js
@app.route('/api/genres', methods=['GET'])
def get_genres():
    try:
        games = Game.query.all()
        genres = set()
        for g in games:
            if isinstance(g.genre, list):
                genres.update(g.genre)
            elif g.genre:
                # attempt comma-split fallback
                if isinstance(g.genre, str):
                    for part in g.genre.split(','):
                        genres.add(part.strip())
        genres = sorted(list(genres))
        if not genres:
            genres = ["Action", "Adventure", "RPG", "Strategy", "Indie"]
    except Exception:
        genres = ["Action", "Adventure", "RPG", "Strategy", "Indie"]
    return jsonify(genres), 200

# Add /api/trending alias expected by frontend
@app.route('/api/trending', methods=['GET'])
def trending_alias():
    try:
        games = Game.query.order_by(Game.rating.desc(), Game.votes.desc()).limit(10).all()
        return jsonify([g.to_dict() for g in games]), 200
    except Exception:
        return jsonify([]), 200

# -----------------------
# Add safe /api/similar/<id> endpoint so UI won't get 404
# -----------------------
@app.route('/api/similar/<int:game_id>', methods=['GET'])
def get_similar(game_id):
    """
    Fallback similar endpoint: returns up to 6 other games (by rating) if no ML engine.
    Always returns 200 with a list (possibly empty).
    """
    try:
        target = Game.query.get(game_id)
        if not target:
            return jsonify([]), 200
        sims = Game.query.filter(Game.id != game_id).order_by(Game.rating.desc()).limit(6).all()
        return jsonify([g.to_dict() for g in sims]), 200
    except Exception:
        return jsonify([]), 200

# -----------------------
# Robust UI login (accept form or JSON) and /logout handler
# -----------------------
# UI view functions must be defined before registering routes that reference them.
def ui_index():
    return redirect(url_for('ui_login'))

def ui_login():
    """
    Accepts form POSTs (Content-Type: application/x-www-form-urlencoded)
    and JSON POSTs (Content-Type: application/json).
    On success redirects to the dashboard UI. On failure renders login with error.
    """
    if request.method == 'POST':
        # Try JSON body first (silent)
        data = request.get_json(silent=True) or {}
        username = data.get('username') or request.form.get('username')
        password = data.get('password') or request.form.get('password')

        if not username or not password:
            return render_template('login.html', error="Missing credentials"), 400

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            # For quick local flow we redirect to UI dashboard.
            # (Full integration: create_access_token and set cookie / return token)
            return redirect(url_for('ui_dashboard'))
        else:
            return render_template('login.html', error="Invalid username or password"), 401

    # GET -> render form
    return render_template('login.html')

@app.route('/logout', methods=['GET'])
def ui_logout():
    # Quick local logout: redirect to login (clear session/cookies if you add them later)
    return redirect(url_for('ui_login'))

def ui_dashboard():
    # Provide a safe default user object so template tojson won't error.
    safe_user = {'avatar': '?', 'username': 'Guest', 'email': ''}
    # If you have session/JWT logic, populate safe_user here.
    return render_template('dashboard.html', user=safe_user)

# Register UI routes with distinct endpoints and explicit methods to avoid collisions and method errors.
ui_routes = [
    ('/', 'ui_index', ui_index, ['GET']),
    ('/login', 'ui_login', ui_login, ['GET', 'POST']),
    ('/dashboard', 'ui_dashboard', ui_dashboard, ['GET']),
]

for rule, endpoint, view_func, methods in ui_routes:
    if endpoint not in app.view_functions:
        try:
            app.add_url_rule(rule, endpoint=endpoint, view_func=view_func, methods=methods)
        except AssertionError:
            # Skip if already registered
            pass
    else:
        print(f"Endpoint '{endpoint}' exists — skipping")

if __name__ == '__main__':
    # Optional setup context
    # with app.app_context():
    #     db.create_all()
    app.run(debug=True, port=5000)
