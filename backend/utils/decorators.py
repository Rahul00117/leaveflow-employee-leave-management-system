from functools import wraps

from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from models import User


def role_required(role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = User.query.get(int(get_jwt_identity()))
            if not user or not user.is_active:
                return jsonify({"message": "User not found or inactive."}), 401
            if user.role != role:
                return jsonify({"message": "Forbidden."}), 403
            # Enforce password change at the backend level so employees cannot bypass the UI.
            if user.must_change_password and request.path != "/api/auth/change-password":
                return jsonify({"message": "Password change required."}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
