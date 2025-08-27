# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime


db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="user")
    name = db.Column(db.String(100), default="")
    profile_image = db.Column(db.String(100), default="default.png")
    last_login = db.Column(db.DateTime, nullable=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    content = db.Column(db.Text)  # ⬅ gesamter Buchtext oder HTML
    formatted_content = db.Column(db.Text)  # 🆕 formatiert von Nutzern
    backup_content = db.Column(db.Text)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), index=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), index=True)

    user = db.relationship('User', backref='comments')
    book = db.relationship('Book', backref='comments')

class BookVersion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), index=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    book = db.relationship('Book', backref='versions')


class ReadingProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False, index=True)
    scroll = db.Column(db.Integer, default=0)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='reading_progress')
    book = db.relationship('Book', backref='progress_entries')
    
    # Zusammengesetzter Index für häufige Abfragen
    __table_args__ = (db.Index('ix_user_book_progress', 'user_id', 'book_id'),)
