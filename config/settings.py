# config/settings.py

class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///site.db' # SQLite database
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'a_very_secret_key_for_practice' # For Flask sessions/JWT if you add it later