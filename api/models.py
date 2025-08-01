# api/models.py

# --- FIX: Import db directly from the 'app' module now that it's a global instance there ---
from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# --- User Model ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to UserRole for many-to-many with Role
    user_roles = db.relationship('UserRole', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'

# --- Role Model ---
class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))

    # Relationship to UserRole for many-to-many with User
    role_users = db.relationship('UserRole', backref='role', lazy=True)

    def __repr__(self):
        return f'<Role {self.name}>'

# --- UserRole Association Table Model ---
class UserRole(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)

    def __repr__(self):
        return f'<UserRole UserID:{self.user_id} RoleID:{self.role_id}>'