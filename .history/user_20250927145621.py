from flask import Blueprint, jsonify
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# blueprint خاص بالـ users
user_bp = Blueprint("user", __name__)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email
        }

# route بسيط يرجع كل المستخدمين كـ JSON
@user_bp.route("/users")
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])
