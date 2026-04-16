from datetime import date

from sqlalchemy import extract

from extensions import db
from models import LeaveRequest, User
from utils.validators import parse_date, validate_leave_type


class LeaveService:
    @staticmethod
    def apply_leave(user, data):
        leave_type = validate_leave_type(data.get("leave_type"))
        start_date = parse_date(data.get("start_date"), "Start date")
        end_date = parse_date(data.get("end_date"), "End date")
        reason = (data.get("reason") or "").strip()

        if not reason:
            raise ValueError("Reason is required.")
        if end_date < start_date:
            raise ValueError("End date cannot be before start date.")

        total_days = (end_date - start_date).days + 1
        if total_days <= 0:
            raise ValueError("Leave days must be greater than zero.")

        overlap = LeaveRequest.query.filter(
            LeaveRequest.user_id == user.id,
            LeaveRequest.status.in_(["pending", "approved"]),
            LeaveRequest.start_date <= end_date,
            LeaveRequest.end_date >= start_date,
        ).first()
        if overlap:
            raise ValueError("Overlapping leave request already exists.")

        balance_value = getattr(user.leave_balance, leave_type)
        if total_days > balance_value:
            raise ValueError("Requested leave exceeds remaining balance.")

        leave_request = LeaveRequest(
            user_id=user.id,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            total_days=total_days,
            reason=reason,
            status="pending",
        )
        db.session.add(leave_request)
        db.session.commit()
        return leave_request

    @staticmethod
    def list_my_leaves(user):
        return [leave.to_dict() for leave in LeaveRequest.query.filter_by(user_id=user.id).order_by(LeaveRequest.created_at.desc()).all()]

    @staticmethod
    def list_all_leaves(params):
        query = LeaveRequest.query
        status = (params.get("status") or "").strip()
        employee_id = params.get("employee_id")
        month = params.get("month")
        year = params.get("year")

        if status:
            query = query.filter(LeaveRequest.status == status)
        if employee_id:
            query = query.join(LeaveRequest.user)
            employee_id_str = str(employee_id).strip()
            if employee_id_str.upper().startswith("EMP"):
                query = query.filter(User.employee_id == employee_id_str.upper())
            else:
                query = query.filter(User.id == int(employee_id_str))
        if month:
            query = query.filter(extract("month", LeaveRequest.start_date) == int(month))
        if year:
            query = query.filter(extract("year", LeaveRequest.start_date) == int(year))

        return [leave.to_dict() for leave in query.order_by(LeaveRequest.created_at.desc()).all()]

    @staticmethod
    def approve_leave(leave_request, admin_comment=None):
        if leave_request.status != "pending":
            raise ValueError("Only pending leaves can be approved.")

        balance = leave_request.user.leave_balance
        current_balance = getattr(balance, leave_request.leave_type)
        if leave_request.total_days > current_balance:
            raise ValueError("Insufficient leave balance.")

        setattr(balance, leave_request.leave_type, current_balance - leave_request.total_days)
        leave_request.status = "approved"
        leave_request.admin_comment = (admin_comment or "").strip() or None
        db.session.commit()
        return leave_request

    @staticmethod
    def reject_leave(leave_request, admin_comment=None):
        if leave_request.status != "pending":
            raise ValueError("Only pending leaves can be rejected.")
        leave_request.status = "rejected"
        leave_request.admin_comment = (admin_comment or "").strip() or None
        db.session.commit()
        return leave_request

    @staticmethod
    def employee_metrics(user):
        today = date.today()
        approved = LeaveRequest.query.filter_by(user_id=user.id, status="approved")
        month_count = approved.filter(extract("month", LeaveRequest.start_date) == today.month).count()
        year_count = approved.filter(extract("year", LeaveRequest.start_date) == today.year).count()
        recent = [
            item.to_dict()
            for item in LeaveRequest.query.filter_by(user_id=user.id)
            .order_by(LeaveRequest.created_at.desc())
            .limit(5)
            .all()
        ]
        return {
            "balances": user.leave_balance.to_dict(),
            "leaves_this_month": month_count,
            "leaves_this_year": year_count,
            "recent_requests": recent,
        }
