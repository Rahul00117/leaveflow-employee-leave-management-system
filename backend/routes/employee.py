from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from models import User
from services.leave_service import LeaveService
from utils.decorators import role_required


employee_bp = Blueprint("employee", __name__, url_prefix="/api/leaves")


@employee_bp.post("/apply")
@role_required("employee")
def apply_leave():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json() or {}
    try:
        leave = LeaveService.apply_leave(user, data)
        return jsonify({"message": "Leave applied successfully.", "leave": leave.to_dict()}), 201
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@employee_bp.get("/my")
@role_required("employee")
def my_leaves():
    user = User.query.get(int(get_jwt_identity()))
    return jsonify({"items": LeaveService.list_my_leaves(user), "metrics": LeaveService.employee_metrics(user)})
