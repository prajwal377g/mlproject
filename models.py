from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar_url = db.Column(db.String(500), default='')
    _wishlist = db.Column('wishlist', db.Text, default='[]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def wishlist(self):
        return json.loads(self._wishlist)
    
    @wishlist.setter
    def wishlist(self, value):
        self._wishlist = json.dumps(value)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatar_url': self.avatar_url,
            'wishlist': self.wishlist,
            'created_at': self.created_at.isoformat()
        }

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    _genre = db.Column('genre', db.Text, nullable=False)
    _tags = db.Column('tags', db.Text, nullable=False)
    _platform = db.Column('platform', db.Text, nullable=False)
    rating = db.Column(db.Float, default=0.0)
    votes = db.Column(db.Integer, default=0)
    year = db.Column(db.Integer)
    image = db.Column(db.String(500))
    trailer = db.Column(db.String(500))
    developer = db.Column(db.String(200))
    estimated_hours = db.Column(db.Float, default=10.0)
    is_multiplayer = db.Column(db.Boolean, default=False)
    
    @property
    def genre(self):
        return json.loads(self._genre)
    
    @genre.setter
    def genre(self, value):
        self._genre = json.dumps(value)

    @property
    def tags(self):
        return json.loads(self._tags)
    
    @tags.setter
    def tags(self, value):
        self._tags = json.dumps(value)

    @property
    def platform(self):
        return json.loads(self._platform)
    
    @platform.setter
    def platform(self, value):
        self._platform = json.dumps(value)
        
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'genre': self.genre,
            'tags': self.tags,
            'platform': self.platform,
            'rating': self.rating,
            'votes': self.votes,
            'year': self.year,
            'image': self.image,
            'trailer': self.trailer,
            'developer': self.developer,
            'estimated_hours': self.estimated_hours,
            'is_multiplayer': self.is_multiplayer
        }

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Playtime(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=False)
    hours = db.Column(db.Float, default=0.0)
    last_played = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'game_id': self.game_id,
            'hours': self.hours,
            'last_played': self.last_played.isoformat()
        }

class Blog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Admin')
    image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    _tags = db.Column('tags', db.Text, default='[]')

    @property
    def tags(self):
        return json.loads(self._tags)
    
    @tags.setter
    def tags(self, value):
        self._tags = json.dumps(value)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'author': self.author,
            'image_url': self.image_url,
            'tags': self.tags,
            'created_at': self.created_at.isoformat()
        }
