# api/routes.py

from flask_restx import Resource, abort
from flask import request # Import the 'request' object at the top level
from functools import wraps
import logging

# --- FIX: Use relative imports for modules within the same package ('api') ---
from .models import User, Role, UserRole

# --- FIX: Import the user_ns Namespace from the main app, as it's defined there ---
from app import user_ns 

log = logging.getLogger(__name__)

# --- Dummy token_required decorator for practice ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # In a real project, this would validate a JWT token from the request header.
        # For this practice, we'll just check if the 'Authorization' header is present.
        if 'Authorization' not in request.headers:
            return {"message": "Authorization header is missing."}, 401
        
        # In a real scenario, you would decode and validate the JWT here.
        # For example:
        # try:
        #     token = request.headers['Authorization'].split(" ")[1]
        #     data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
        #     request.user_id = data['user_id'] # Store user_id for later use
        # except Exception as e:
        #     return {"message": f"Token is invalid: {e}"}, 401

        return f(*args, **kwargs)
    return decorated
# --- End Dummy token_required ---


@user_ns.route("/get_user_roles/<int:user_id>")
@user_ns.doc(params={'user_id': 'The ID of the user to retrieve roles for'})
class GetUserRoles(Resource):
    @token_required # Use your placeholder token_required
    @user_ns.doc("Get User's Detailed Roles")
    @user_ns.response(200, "User roles fetched successfully.")
    @user_ns.response(400, "Validation Error or User Not Found.")
    @user_ns.doc(security=["Authorization", "Token-Type"])
    def get(self, user_id):
        try:
            if not user_id:
                return {"message": "User ID is required."}, 400

            user = User.query.filter_by(id=user_id).first()
            
            if not user:
                return {"message": "User does not exist."}, 400

            user_data = {
                "user_id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else None,
                "updated_at": user.updated_at.strftime("%Y-%m-%d %H:%M:%S") if user.updated_at else None,
            }

            roles_data = []
            for user_role in user.user_roles:
                role = user_role.role
                if role:
                    roles_data.append({
                        "role_id": role.id,
                        "role_name": role.name,
                        "description": role.description if role.description else "No description"
                    })
            
            user_data["roles"] = roles_data

            return {
                "message": "User roles fetched successfully.",
                "success": True,
                "data": user_data
            }, 200

        except Exception as e:
            log.exception(f"Error fetching user roles for user_id {user_id}: {e}")
            abort(400, {"success": False, "message": f"An unexpected error occurred: {e}"})