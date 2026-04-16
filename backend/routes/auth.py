from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from extensions import db
from models import User
from services.auth_service import AuthService


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
def login():
    data = request.get_json() or {}
    try:
        result = AuthService.login(data.get("identifier"), data.get("password"))
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@auth_bp.get("/me")
@jwt_required()
def me():
    user = User.query.get(int(get_jwt_identity()))
    if not user or not user.is_active:
        return jsonify({"message": "User not found or inactive."}), 401
    return jsonify({"user": user.to_dict()})


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    user = User.query.get(int(get_jwt_identity()))
    if not user or not user.is_active:
        return jsonify({"message": "User not found or inactive."}), 401
    data = request.get_json() or {}
    try:
        AuthService.change_password(user, data.get("current_password"), data.get("new_password"))
        db.session.commit()
        return jsonify({"message": "Password updated successfully."})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({"message": str(exc)}), 400
