# app.py

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restx import Api, Namespace
from config.settings import Config
import os

# Create the db instance globally, but don't bind it to the app yet.
db = SQLAlchemy()

# Define the namespace globally. We'll register it later.
user_ns = Namespace('users', description='User and Role management operations')

def create_app(config_class=Config):
    """
    Application factory function to create a Flask app instance.
    This pattern is a best practice for configuring and running Flask apps.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Now, initialize the db and api with the app instance.
    db.init_app(app)

    # Setup Flask-RESTx API
    api = Api(app,
              version='1.0',
              title='AI Access Manager Practice API',
              description='Practice API for managing user and role access',
              doc='/docs',
              security='Bearer Auth',
              authorizations={
                  'Bearer Auth': {
                      'type': 'apiKey',
                      'in': 'header',
                      'name': 'Authorization',
                      'description': 'Enter your JWT token here (e.g., Bearer <token>)'
                  }
              })
    
    # Add the user namespace to the API
    api.add_namespace(user_ns)

    # --- FIX: This import is now inside the function, ensuring that the `app` and
    # `db` objects are fully initialized before `routes` attempts to use them.
    # This is a very reliable way to avoid circular import issues and registration problems.
    from api import routes
    from api import models # Ensure models are also imported here for db.create_all()

    return app

# --- Database Initialization Function ---
def init_db(app_instance):
    with app_instance.app_context():
        # Ensure all models are imported and known to SQLAlchemy
        from api import models
        db.create_all()

        # Add a default role if it doesn't exist
        admin_role = models.Role.query.filter_by(name='Admin').first()
        if not admin_role:
            admin_role = models.Role(name='Admin', description="Administrator role with full access.")
            db.session.add(admin_role)
            db.session.commit()
            print("Default 'Admin' role created.")

        # Add a default user if it doesn't exist
        default_user = models.User.query.filter_by(email='admin@example.com').first()
        if not default_user:
            default_user = models.User(name='Practice Admin', email='admin@example.com')
            default_user.set_password('password123')
            db.session.add(default_user)
            db.session.commit()
            print("Default 'admin@example.com' user created.")

            if admin_role and default_user:
                user_role_link = models.UserRole(user_id=default_user.id, role_id=admin_role.id)
                db.session.add(user_role_link)
                db.session.commit()
                print("Default user assigned 'Admin' role.")
            else:
                print("Could not assign Admin role to default user: role or user not found/created.")

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        init_db(app) # Pass the app instance to the init_db function
    app.run(debug=True)