from io import BytesIO

from flask import Blueprint, current_app, jsonify, request, send_file

from models import LeaveRequest, User
from services.dashboard_service import DashboardService
from services.employee_service import EmployeeService
from services.export_service import ExportService
from services.leave_service import LeaveService
from utils.decorators import role_required


admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/dashboard")
@role_required("admin")
def dashboard():
    return jsonify(DashboardService.get_admin_dashboard())


@admin_bp.post("/employees")
@role_required("admin")
def create_employee():
    try:
        user = EmployeeService.create_employee(request.form, request.files.get("photo"), current_app.config)
        return jsonify({"message": "Employee created successfully.", "user": user.to_dict()}), 201
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@admin_bp.get("/employees")
@role_required("admin")
def list_employees():
    return jsonify(EmployeeService.list_employees(request.args))


@admin_bp.get("/employees/<int:user_id>")
@role_required("admin")
def get_employee(user_id):
    user = User.query.filter_by(id=user_id, role="employee").first_or_404()
    return jsonify({"user": user.to_dict()})


@admin_bp.put("/employees/<int:user_id>")
@role_required("admin")
def update_employee(user_id):
    user = User.query.filter_by(id=user_id, role="employee").first_or_404()
    payload = request.form if request.form else (request.get_json() or {})
    try:
        updated = EmployeeService.update_employee(user, payload, request.files.get("photo"), current_app.config)
        return jsonify({"message": "Employee updated successfully.", "user": updated.to_dict()})
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@admin_bp.post("/employees/<int:user_id>/reset-password")
@role_required("admin")
def reset_password(user_id):
    user = User.query.filter_by(id=user_id, role="employee").first_or_404()
    try:
        EmployeeService.reset_password(user)
        return jsonify({"message": "Password reset successfully.", "password": user.employee_id})
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@admin_bp.delete("/employees/<int:user_id>")
@role_required("admin")
def delete_employee(user_id):
    user = User.query.filter_by(id=user_id, role="employee").first_or_404()
    EmployeeService.delete_employee(user)
    return jsonify({"message": "Employee deleted successfully."})


@admin_bp.get("/export/all")
@role_required("admin")
def export_all():
    content, filename, mimetype = ExportService.export_all(request.args.get("format", "csv"))
    return send_file(BytesIO(content), as_attachment=True, download_name=filename, mimetype=mimetype)


@admin_bp.get("/export/employee/<int:user_id>")
@role_required("admin")
def export_employee(user_id):
    user = User.query.filter_by(id=user_id, role="employee").first_or_404()
    content, filename, mimetype = ExportService.export_employee(user, request.args.get("format", "csv"))
    return send_file(BytesIO(content), as_attachment=True, download_name=filename, mimetype=mimetype)


@admin_bp.get("/leaves")
@role_required("admin")
def list_leaves():
    return jsonify({"items": LeaveService.list_all_leaves(request.args)})


@admin_bp.put("/leaves/<int:leave_id>/approve")
@role_required("admin")
def approve_leave(leave_id):
    leave_request = LeaveRequest.query.get_or_404(leave_id)
    payload = request.get_json() or {}
    try:
        leave = LeaveService.approve_leave(leave_request, payload.get("admin_comment"))
        return jsonify({"message": "Leave approved successfully.", "leave": leave.to_dict()})
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400


@admin_bp.put("/leaves/<int:leave_id>/reject")
@role_required("admin")
def reject_leave(leave_id):
    leave_request = LeaveRequest.query.get_or_404(leave_id)
    payload = request.get_json() or {}
    try:
        leave = LeaveService.reject_leave(leave_request, payload.get("admin_comment"))
        return jsonify({"message": "Leave rejected successfully.", "leave": leave.to_dict()})
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400
