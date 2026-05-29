from app import app
from models import db, Game, User, Playtime, Rating, Blog
import random
from werkzeug.security import generate_password_hash

games_data = [
    {"title": "Elden Ring", "genre": ["RPG", "Action", "Open World"], "developer": "FromSoftware", "year": 2022},
    {"title": "The Witcher 3", "genre": ["RPG", "Open World", "Adventure"], "developer": "CD Projekt Red", "year": 2015},
    {"title": "Cyberpunk 2077", "genre": ["RPG", "Open World", "Action"], "developer": "CD Projekt Red", "year": 2020},
    {"title": "God of War Ragnarök", "genre": ["Action", "Adventure", "RPG"], "developer": "Santa Monica Studio", "year": 2022},
    {"title": "Red Dead Redemption 2", "genre": ["Open World", "Action", "Adventure"], "developer": "Rockstar Games", "year": 2018},
    {"title": "Hollow Knight", "genre": ["Metroidvania", "Platformer", "Indie"], "developer": "Team Cherry", "year": 2017},
    {"title": "Hades", "genre": ["Roguelike", "Action", "Indie"], "developer": "Supergiant Games", "year": 2020},
    {"title": "Minecraft", "genre": ["Sandbox", "Survival", "Creative"], "developer": "Mojang", "year": 2011},
    {"title": "Grand Theft Auto V", "genre": ["Open World", "Action", "Crime"], "developer": "Rockstar North", "year": 2013},
    {"title": "Sekiro: Shadows Die Twice", "genre": ["Action", "Soulslike", "Stealth"], "developer": "FromSoftware", "year": 2019},
    {"title": "Bloodborne", "genre": ["Action", "RPG", "Soulslike"], "developer": "FromSoftware", "year": 2015},
    {"title": "Dark Souls III", "genre": ["RPG", "Action", "Soulslike"], "developer": "FromSoftware", "year": 2016},
    {"title": "Ghost of Tsushima", "genre": ["Action", "Adventure", "Open World"], "developer": "Sucker Punch", "year": 2020},
    {"title": "Horizon Zero Dawn", "genre": ["Action", "RPG", "Open World"], "developer": "Guerrilla Games", "year": 2017},
    {"title": "Spider-Man", "genre": ["Action", "Adventure", "Open World"], "developer": "Insomniac Games", "year": 2018},
    {"title": "The Last of Us Part I", "genre": ["Action", "Adventure", "Survival"], "developer": "Naughty Dog", "year": 2013},
    {"title": "The Last of Us Part II", "genre": ["Action", "Adventure", "Survival"], "developer": "Naughty Dog", "year": 2020},
    {"title": "Uncharted 4: A Thief's End", "genre": ["Action", "Adventure"], "developer": "Naughty Dog", "year": 2016},
    {"title": "Portal 2", "genre": ["Puzzle", "Platformer", "Co-op"], "developer": "Valve", "year": 2011},
    {"title": "Half-Life 2", "genre": ["FPS", "Sci-Fi", "Action"], "developer": "Valve", "year": 2004},
]

prefixes = ["Shadow of", "Legend of", "Age of", "World of", "Rise of", "Call to", "Return to", "Dawn of", "Empire of", "Heroes of"]
nouns = ["War", "Destiny", "Kings", "Gods", "Darkness", "Light", "Eternity", "Steel", "Blood", "Magic", "Chaos", "Souls", "Legends", "Myths"]
suffixes = ["Reborn", "Awakening", "Origins", "Revenge", "Chronicles", "Legacy", "Shattered", "Ascension", "Fallen", "Unlimited"]

def generate_synthetic_games(count=85):
    synthetic = []
    base_genres = [["RPG", "Fantasy"], ["FPS", "Shooter"], ["Action", "Adventure"], ["Strategy", "RTS"], ["Simulation", "Sandbox"], ["Racing", "Sports"], ["Horror", "Survival"]]
    developers = ["EA Games", "Ubisoft", "Activision", "Square Enix", "Capcom", "Bethesda", "Nintendo", "Bandai Namco", "Sega", "Epic Games"]
    
    for _ in range(count):
        title = f"{random.choice(prefixes)} {random.choice(nouns)}: {random.choice(suffixes)}"
        genre = random.choice(base_genres)
        developer = random.choice(developers)
        year = random.randint(2010, 2024)
        
        synthetic.append({
            "title": title,
            "genre": genre,
            "developer": developer,
            "year": year
        })
    return synthetic

all_games = games_data + generate_synthetic_games(85)

def seed():
    with app.app_context():
        # Drop all tables and recreate to ensure schema is fresh
        db.drop_all()
        db.create_all()
        
        print("Creating admin user...")
        admin = User(
            username="admin",
            email="admin@gameapp.com",
            password_hash=generate_password_hash("admin123")
        )
        db.session.add(admin)
        db.session.commit()

        print(f"Seeding {len(all_games)} games...")
        created_games = []
        for g in all_games:
            is_multiplayer = random.choice([True, False])
            tags = g["genre"] + ["single player" if not is_multiplayer else "multiplayer", "bestseller", "trending"]
            game = Game(
                title=g["title"],
                description=f"An amazing {', '.join(g['genre'])} game developed by {g['developer']}. Immerse yourself in the world of {g['title']}.",
                genre=g["genre"],
                tags=tags,
                platform=["PC", "PS5", "Xbox"] if random.choice([True, False]) else ["PC"],
                rating=round(random.uniform(3.5, 9.9), 1),
                votes=random.randint(100, 500000),
                year=g["year"],
                image="https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=800&q=80",
                trailer="https://www.youtube.com/embed/dQw4w9WgXcQ",
                developer=g["developer"],
                estimated_hours=round(random.uniform(10.0, 150.0), 1),
                is_multiplayer=is_multiplayer
            )
            db.session.add(game)
            created_games.append(game)
        
        db.session.commit()

        print("Seeding ratings and playtimes for collaborative filtering...")
        users = [admin]
        for i in range(1, 10):
            user = User(
                username=f"gamer{i}",
                email=f"gamer{i}@gameapp.com",
                password_hash=generate_password_hash("password123")
            )
            db.session.add(user)
            users.append(user)
        db.session.commit()

        for u in users:
            # Each user rates 10-20 games
            rated_games = random.sample(created_games, random.randint(10, 20))
            for g in rated_games:
                rating = Rating(user_id=u.id, game_id=g.id, rating=round(random.uniform(2.0, 5.0), 1))
                playtime = Playtime(user_id=u.id, game_id=g.id, hours=round(random.uniform(5.0, 200.0), 1))
                db.session.add(rating)
                db.session.add(playtime)

        db.session.commit()
        print("Database seeded successfully with games, users, and ratings!")

if __name__ == "__main__":
    seed()
