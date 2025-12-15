from datetime import datetime, timedelta

from flask_login import UserMixin

from app import db


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(128), nullable=False, unique=True)
    password = db.Column(db.String(512), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship('Profiles', backref='user', uselist=False)

    def __repr__(self):
        return f'<User {self.id}>'


class Profiles(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(20), nullable=False, unique=True)
    avatarka = db.Column(db.String)
    bg_profile = db.Column(db.String)
    count_comment = db.Column(db.Integer, nullable=False)
    count_achievement = db.Column(db.Integer, nullable=False)
    count_game_buy = db.Column(db.Integer, nullable=False)
    count_feedback = db.Column(db.Integer, nullable=False)
    games_in_basket = db.Column(db.String, default='')

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    def __repr__(self):
        return f'<Profile {self.id}>'


class Comments(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(2000), nullable=False)
    datetime_post = db.Column(db.DateTime, default=datetime.utcnow() + timedelta(hours=5))
    
    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    profile = db.relationship('Profiles', backref='comments', uselist=False)

    game_id = db.Column(db.Integer, db.ForeignKey('games.id'), nullable=False)
    game = db.relationship('Games', backref='comments', uselist=False)

    def __repr__(self):
        return f'<Comment {self.id}>'


class Games(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    about = db.Column(db.String(1024), nullable=False)
    genres= db.Column(db.String(64), nullable=False)
    release_date = db.Column(db.Date, nullable=False)
    discount = db.Column(db.String(2), nullable=False)
    url_foto = db.Column(db.String, nullable=False)
    url_banner = db.Column(db.String, nullable=False)
    developers = db.Column(db.String(64), nullable=False)

    def __repr__(self):
        return f'<Game {self.id}>'


class KeyGames(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key_game = db.Column(db.String(29), nullable=False)
    validity = db.Column(db.Boolean, default=False)
    
    game_id = db.Column(db.Integer, db.ForeignKey('games.id'))
    game = db.relationship('Games', backref='keygames', uselist=False)

    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'))
    profile = db.relationship('Profiles', backref='keygames', uselist=False)

    def __repr__(self):
        return f'<Key {self.id} {self.validity}>'


class Reviews(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(2000), nullable=False)
    estimation = db.Column(db.Integer, nullable=False)
    datetime_post = db.Column(db.DateTime, default=datetime.utcnow() + timedelta(hours=5))
    
    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    profile = db.relationship('Profiles', backref='reviews', uselist=False)

    game_id = db.Column(db.Integer, db.ForeignKey('games.id'), nullable=False)
    game = db.relationship('Games', backref='reviews', uselist=False)

    def __repr__(self):
        return f'<Review {self.id}>'
    

class Achievements(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    description = db.Column(db.String(64), nullable=False)
    category = db.Column(db.String(2), nullable=False)
    foto_card = db.Column(db.String)
    reward_foto = db.Column(db.String)


class AchievementsList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date_receive = db.Column(db.DateTime, default=datetime.now().date())

    profile_id = db.Column(db.Integer, db.ForeignKey('profiles.id'), nullable=False)
    profile = db.relationship('Profiles', backref='achievementslist', uselist=False)

    achievement_id = db.Column(db.Integer, db.ForeignKey('achievements.id'), nullable=False)
    achievement = db.relationship('Achievements', backref='achievementslist', uselist=False)