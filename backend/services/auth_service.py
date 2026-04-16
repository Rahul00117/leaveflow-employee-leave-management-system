from flask_jwt_extended import create_access_token

from models import User
from utils.validators import validate_password


class AuthService:
    @staticmethod
    def login(identifier, password):
        identifier = (identifier or "").strip()
        password = password or ""

        user = User.query.filter(
            (User.email == identifier.lower()) | (User.employee_id == identifier.upper())
        ).first()

        if not user or not user.is_active or not user.check_password(password):
            raise ValueError("Invalid credentials.")

        # Flask-JWT-Extended/PyJWT expect the JWT subject ('sub') to be a string.
        token = create_access_token(identity=str(user.id))
        return {
            "access_token": token,
            "user": user.to_dict(),
        }

    @staticmethod
    def change_password(user, current_password, new_password):
        if not user.check_password(current_password):
            raise ValueError("Current password is incorrect.")
        validate_password(new_password)
        user.set_password(new_password)
        user.must_change_password = False
        return user
