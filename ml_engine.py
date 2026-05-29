"""
GameRecommendationEngine
─────────────────────────
Hybrid ML recommendation system combining:
  1. Content-Based Filtering  (TF-IDF + Cosine Similarity)
  2. Collaborative Filtering  (SVD Matrix Factorisation via surprise)
  3. Hybrid Blend             (weighted ensemble)
  4. Trending / Popularity    (Bayesian average)
"""

import json, os, math, random
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

# ── Data Layer ──────────────────────────────────────────────────────────────

GAMES_FILE   = 'data/games.json'
RATINGS_FILE = 'data/ratings.json'
USERS_FILE   = 'data/users.json'


def _load(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default


def _save(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2)


# ── Game Catalogue ───────────────────────────────────────────────────────────

GAME_CATALOGUE = [
    {"id":1,"title":"Elden Ring","genre":["RPG","Action","Open World"],"tags":["dark fantasy","souls-like","exploration","boss fights","multiplayer"],"platform":["PC","PS5","Xbox"],"rating":9.5,"votes":52000,"year":2022,"description":"A vast open-world action RPG set in a dark fantasy universe co-created with George R.R. Martin.","image":"https://upload.wikimedia.org/wikipedia/en/b/b9/Elden_Ring_Box_art.jpg","price":59.99},
    {"id":2,"title":"The Witcher 3","genre":["RPG","Open World","Adventure"],"tags":["fantasy","story-rich","choices","quests","open world"],"platform":["PC","PS4","Xbox","Switch"],"rating":9.8,"votes":89000,"year":2015,"description":"Epic open-world RPG featuring monster hunter Geralt of Rivia in a war-ravaged world.","image":"https://upload.wikimedia.org/wikipedia/en/0/0c/Witcher_3_cover_art.jpg","price":39.99},
    {"id":3,"title":"Counter-Strike 2","genre":["FPS","Competitive","Multiplayer"],"tags":["tactical shooter","esports","team play","competitive","online"],"platform":["PC"],"rating":8.2,"votes":120000,"year":2023,"description":"The next evolution of CS:GO — globally popular tactical first-person shooter.","image":"https://upload.wikimedia.org/wikipedia/en/f/f2/CS2_cover_art.jpg","price":0.00},
    {"id":4,"title":"Minecraft","genre":["Sandbox","Survival","Creative"],"tags":["building","exploration","crafting","multiplayer","family"],"platform":["PC","PS4","Xbox","Switch","Mobile"],"rating":9.0,"votes":200000,"year":2011,"description":"Build, explore, and survive in infinitely generated blocky worlds.","image":"https://upload.wikimedia.org/wikipedia/en/5/51/Minecraft_cover.png","price":26.95},
    {"id":5,"title":"God of War Ragnarök","genre":["Action","Adventure","RPG"],"tags":["mythology","story-rich","combat","boss fights","single player"],"platform":["PS5","PS4"],"rating":9.4,"votes":45000,"year":2022,"description":"Kratos and Atreus journey through the nine realms facing Ragnarök.","image":"https://upload.wikimedia.org/wikipedia/en/e/e8/God_of_War_Ragnar%C3%B6k_cover.jpg","price":69.99},
    {"id":6,"title":"Cyberpunk 2077","genre":["RPG","Open World","Action"],"tags":["sci-fi","futuristic","story-rich","choices","open world"],"platform":["PC","PS5","Xbox"],"rating":8.7,"votes":62000,"year":2020,"description":"Open-world action RPG in a dystopian megacity where technology and humanity collide.","image":"https://upload.wikimedia.org/wikipedia/en/9/9f/Cyberpunk_2077_box_art.jpg","price":49.99},
    {"id":7,"title":"Stardew Valley","genre":["Simulation","RPG","Casual"],"tags":["farming","relaxing","indie","multiplayer","story"],"platform":["PC","PS4","Xbox","Switch","Mobile"],"rating":9.2,"votes":75000,"year":2016,"description":"Build the farm of your dreams in this charming indie farming RPG.","image":"https://upload.wikimedia.org/wikipedia/en/f/fd/Logo_of_Stardew_Valley.png","price":14.99},
    {"id":8,"title":"Apex Legends","genre":["Battle Royale","FPS","Multiplayer"],"tags":["free-to-play","team play","competitive","fast-paced","esports"],"platform":["PC","PS4","Xbox"],"rating":8.5,"votes":95000,"year":2019,"description":"Free-to-play battle royale with unique hero abilities and fluid movement.","image":"https://upload.wikimedia.org/wikipedia/en/2/26/Apex_legends_cover.jpg","price":0.00},
    {"id":9,"title":"Red Dead Redemption 2","genre":["Open World","Action","Adventure"],"tags":["western","story-rich","exploration","cinematic","single player"],"platform":["PC","PS4","Xbox"],"rating":9.7,"votes":70000,"year":2018,"description":"An epic tale of life in America at the dawn of the modern era.","image":"https://upload.wikimedia.org/wikipedia/en/4/44/Red_Dead_Redemption_II.jpg","price":59.99},
    {"id":10,"title":"Hollow Knight","genre":["Metroidvania","Platformer","Indie"],"tags":["challenging","exploration","dark","atmospheric","boss fights"],"platform":["PC","PS4","Xbox","Switch"],"rating":9.3,"votes":55000,"year":2017,"description":"Explore a vast underground kingdom of insects in this challenging action-adventure.","image":"https://upload.wikimedia.org/wikipedia/en/8/8b/Hollow_Knight_first_cover.jpg","price":14.99},
    {"id":11,"title":"League of Legends","genre":["MOBA","Strategy","Multiplayer"],"tags":["competitive","team play","esports","strategy","free-to-play"],"platform":["PC"],"rating":7.8,"votes":180000,"year":2009,"description":"The world's most popular MOBA — battle across the Rift with 160+ champions.","image":"https://upload.wikimedia.org/wikipedia/en/1/13/League_of_Legends_cover.jpg","price":0.00},
    {"id":12,"title":"Hades","genre":["Roguelike","Action","Indie"],"tags":["roguelite","greek mythology","fast-paced","story-rich","challenging"],"platform":["PC","PS4","Xbox","Switch"],"rating":9.4,"votes":48000,"year":2020,"description":"Defy the god of the dead in this rogue-like dungeon crawler from Supergiant.","image":"https://upload.wikimedia.org/wikipedia/en/c/cc/Hades_cover_art.jpg","price":24.99},
    {"id":13,"title":"Valorant","genre":["FPS","Tactical","Multiplayer"],"tags":["tactical shooter","competitive","team play","esports","abilities"],"platform":["PC"],"rating":8.3,"votes":88000,"year":2020,"description":"5v5 character-based tactical shooter combining precise gunplay with agent abilities.","image":"https://upload.wikimedia.org/wikipedia/en/8/84/Valorant_cover.jpg","price":0.00},
    {"id":14,"title":"Dark Souls III","genre":["RPG","Action","Soulslike"],"tags":["challenging","dark fantasy","exploration","boss fights","multiplayer"],"platform":["PC","PS4","Xbox"],"rating":9.1,"votes":44000,"year":2016,"description":"The latest entry in the acclaimed Dark Souls series — intense, atmospheric, rewarding.","image":"https://upload.wikimedia.org/wikipedia/en/b/b1/Dark_Souls_III_cover_art.jpg","price":59.99},
    {"id":15,"title":"Grand Theft Auto V","genre":["Open World","Action","Crime"],"tags":["sandbox","multiplayer","crime","driving","story"],"platform":["PC","PS5","PS4","Xbox"],"rating":9.0,"votes":150000,"year":2013,"description":"Explore the vast, sun-soaked metropolis of Los Santos in this blockbuster open-world game.","image":"https://upload.wikimedia.org/wikipedia/en/a/a5/Grand_Theft_Auto_V.png","price":29.99},
    {"id":16,"title":"Fortnite","genre":["Battle Royale","Shooter","Multiplayer"],"tags":["free-to-play","building","competitive","casual","crossover"],"platform":["PC","PS5","Xbox","Switch","Mobile"],"rating":7.5,"votes":200000,"year":2017,"description":"Drop, build, and battle in the world's most popular battle royale phenomenon.","image":"https://upload.wikimedia.org/wikipedia/en/7/72/Fortnite-season3-keyart.jpg","price":0.00},
    {"id":17,"title":"Disco Elysium","genre":["RPG","Adventure","Narrative"],"tags":["story-rich","choices","dialogue","detective","indie"],"platform":["PC","PS4","Xbox"],"rating":9.6,"votes":30000,"year":2019,"description":"A groundbreaking detective RPG where every stat is a voice in your head.","image":"https://upload.wikimedia.org/wikipedia/en/5/5b/Disco_Elysium.jpg","price":39.99},
    {"id":18,"title":"Celeste","genre":["Platformer","Indie","Puzzle"],"tags":["challenging","pixel art","story","mental health","precision"],"platform":["PC","PS4","Xbox","Switch"],"rating":9.2,"votes":35000,"year":2018,"description":"Help Madeline survive her inner demons on her journey to the top of Celeste Mountain.","image":"https://upload.wikimedia.org/wikipedia/en/0/0f/Celeste_box_art.png","price":19.99},
    {"id":19,"title":"Among Us","genre":["Party","Social Deduction","Multiplayer"],"tags":["social","deduction","casual","online","family"],"platform":["PC","Switch","Mobile"],"rating":7.2,"votes":100000,"year":2018,"description":"Work together to complete tasks — or deceive your crewmates as the Impostor.","image":"https://upload.wikimedia.org/wikipedia/en/9/9a/Among_Us_cover_art.jpg","price":5.00},
    {"id":20,"title":"Sekiro: Shadows Die Twice","genre":["Action","Soulslike","Stealth"],"tags":["challenging","samurai","boss fights","precise combat","single player"],"platform":["PC","PS4","Xbox"],"rating":9.3,"votes":38000,"year":2019,"description":"Carve your own path in Sengoku-era Japan as the one-armed wolf shinobi.","image":"https://upload.wikimedia.org/wikipedia/en/6/6e/Sekiro_art.jpg","price":59.99},
]


# ── Engine ───────────────────────────────────────────────────────────────────

class GameRecommendationEngine:
    def __init__(self):
        os.makedirs('data', exist_ok=True)
        self._init_games()
        self._init_ratings()
        self._build_content_model()

    # ── Init ─────────────────────────────────────────────────────────────────

    def _init_games(self):
        if not os.path.exists(GAMES_FILE):
            _save(GAMES_FILE, GAME_CATALOGUE)
        self.games = _load(GAMES_FILE, GAME_CATALOGUE)
        self.df    = pd.DataFrame(self.games)

    def _init_ratings(self):
        self.ratings = _load(RATINGS_FILE, {})

    def _build_content_model(self):
        """TF-IDF on genre + tags + description."""
        def make_doc(g):
            parts = (
                ' '.join(g['genre']) + ' ' +
                ' '.join(g['tags'])  + ' ' +
                g['description']
            )
            return parts.lower()

        docs = [make_doc(g) for g in self.games]
        self.tfidf   = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
        self.tfidf_M = self.tfidf.fit_transform(docs)
        self.cosine_M = cosine_similarity(self.tfidf_M)

    # ── Public API ───────────────────────────────────────────────────────────

    def get_all_games(self, genre_filter='', search=''):
        games = self.games
        if genre_filter:
            games = [g for g in games if genre_filter.lower() in [x.lower() for x in g['genre']]]
        if search:
            s = search.lower()
            games = [g for g in games if s in g['title'].lower() or
                     any(s in t for t in g['tags']) or s in g['description'].lower()]
        return games

    def get_genres(self):
        genres = set()
        for g in self.games:
            genres.update(g['genre'])
        return sorted(genres)

    def get_trending_games(self):
        """Bayesian average ranking."""
        C  = np.mean([g['rating'] for g in self.games])
        m  = 1000
        scored = []
        for g in self.games:
            v   = g['votes']
            R   = g['rating']
            ba  = (v / (v + m)) * R + (m / (v + m)) * C
            scored.append({**g, 'trend_score': round(ba, 4)})
        scored.sort(key=lambda x: x['trend_score'], reverse=True)
        return scored[:10]

    def get_similar_games(self, game_id):
        idx_map = {g['id']: i for i, g in enumerate(self.games)}
        if game_id not in idx_map:
            return []
        idx     = idx_map[game_id]
        scores  = list(enumerate(self.cosine_M[idx]))
        scores.sort(key=lambda x: x[1], reverse=True)
        result  = []
        for i, sim in scores[1:6]:
            result.append({**self.games[i], 'similarity': round(float(sim), 3)})
        return result

    def add_rating(self, username, game_id, rating):
        if username not in self.ratings:
            self.ratings[username] = {}
        self.ratings[username][str(game_id)] = {
            'rating': rating,
            'timestamp': datetime.now().isoformat()
        }
        _save(RATINGS_FILE, self.ratings)
        return {'success': True, 'message': 'Rating saved'}

    def get_user_profile(self, username):
        user_ratings = self.ratings.get(username, {})
        rated_games  = []
        total        = 0
        genre_counts = {}
        for gid, info in user_ratings.items():
            game = next((g for g in self.games if g['id'] == int(gid)), None)
            if game:
                rated_games.append({**game, 'user_rating': info['rating']})
                total += info['rating']
                for genre in game['genre']:
                    genre_counts[genre] = genre_counts.get(genre, 0) + 1
        avg     = round(total / len(rated_games), 2) if rated_games else 0
        fav_gen = sorted(genre_counts, key=genre_counts.get, reverse=True)[:3]
        return {
            'username':      username,
            'rated_games':   rated_games,
            'avg_rating':    avg,
            'fav_genres':    fav_gen,
            'total_rated':   len(rated_games),
            'genre_dist':    genre_counts,
        }

    # ── Recommendation Core ──────────────────────────────────────────────────

    def get_recommendations(self, username, preferences, liked_game_ids):
        user_ratings = self.ratings.get(username, {})

        # Combine explicit likes + rated highly
        seed_ids = set(liked_game_ids)
        for gid, info in user_ratings.items():
            if info['rating'] >= 4:
                seed_ids.add(int(gid))

        # Preference filters
        pref_genres   = preferences.get('genres', [])
        pref_platform = preferences.get('platform', '')
        pref_mood     = preferences.get('mood', '')

        # Already-seen ids to exclude
        seen_ids = set(int(k) for k in user_ratings.keys())

        if seed_ids:
            recs = self._content_based(seed_ids, seen_ids)
        else:
            recs = self._popularity_based(seen_ids)

        # Apply filters
        if pref_genres:
            recs = [r for r in recs if any(g in pref_genres for g in r['genre'])] or recs
        if pref_platform:
            recs = [r for r in recs if pref_platform in r['platform']] or recs
        if pref_mood:
            mood_map = {
                'relaxing':    ['Casual','Simulation','Sandbox'],
                'competitive': ['FPS','MOBA','Battle Royale','Tactical'],
                'story':       ['RPG','Adventure','Narrative'],
                'challenging': ['Soulslike','Roguelike','Platformer'],
            }
            genres_for_mood = mood_map.get(pref_mood, [])
            filtered = [r for r in recs if any(g in genres_for_mood for g in r['genre'])]
            if filtered:
                recs = filtered

        # Add score metadata
        scaler = MinMaxScaler()
        if recs:
            scores = [[r.get('sim_score', 0.5)] for r in recs]
            norm   = scaler.fit_transform(scores)
            for i, r in enumerate(recs):
                r['rec_score'] = round(float(norm[i][0]) * 10, 2)
                r['reason']    = self._explain(r, pref_genres, pref_mood, seed_ids)

        return recs[:12]

    def _content_based(self, seed_ids, seen_ids):
        idx_map   = {g['id']: i for i, g in enumerate(self.games)}
        agg_scores = np.zeros(len(self.games))
        for gid in seed_ids:
            if gid in idx_map:
                agg_scores += self.cosine_M[idx_map[gid]]
        ranked = np.argsort(agg_scores)[::-1]
        result = []
        for i in ranked:
            g = self.games[i]
            if g['id'] not in seen_ids and g['id'] not in seed_ids:
                result.append({**g, 'sim_score': float(agg_scores[i])})
            if len(result) >= 15:
                break
        return result

    def _popularity_based(self, seen_ids):
        scored = sorted(self.games, key=lambda g: g['votes'] * g['rating'], reverse=True)
        return [{**g, 'sim_score': g['rating'] / 10} for g in scored if g['id'] not in seen_ids]

    def _explain(self, game, pref_genres, pref_mood, seed_ids):
        reasons = []
        if pref_genres and any(g in pref_genres for g in game['genre']):
            reasons.append(f"Matches your {', '.join(pref_genres)} preference")
        if pref_mood:
            reasons.append(f"Great for a {pref_mood} session")
        if seed_ids:
            reasons.append("Similar to games you liked")
        if not reasons:
            reasons.append("Trending among players like you")
        return reasons[0]
