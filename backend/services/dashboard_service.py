from datetime import date

from sqlalchemy import extract, func

from models import LeaveRequest, User


class DashboardService:
    @staticmethod
    def get_admin_dashboard():
        today = date.today()
        approved_query = LeaveRequest.query.filter_by(status="approved")

        type_rows = (
            LeaveRequest.query.with_entities(LeaveRequest.leave_type, func.count(LeaveRequest.id))
            .group_by(LeaveRequest.leave_type)
            .all()
        )
        monthly_rows = (
            LeaveRequest.query.with_entities(
                extract("month", LeaveRequest.start_date).label("month"),
                func.count(LeaveRequest.id),
            )
            .filter(extract("year", LeaveRequest.start_date) == today.year)
            .group_by("month")
            .order_by("month")
            .all()
        )

        return {
            "total_employees": User.query.filter_by(role="employee").count(),
            "pending_requests": LeaveRequest.query.filter_by(status="pending").count(),
            "approved_requests": LeaveRequest.query.filter_by(status="approved").count(),
            "rejected_requests": LeaveRequest.query.filter_by(status="rejected").count(),
            "leaves_this_month": approved_query.filter(extract("month", LeaveRequest.start_date) == today.month).count(),
            "leaves_this_year": approved_query.filter(extract("year", LeaveRequest.start_date) == today.year).count(),
            "leave_type_chart": [{"label": row[0].title(), "value": row[1]} for row in type_rows],
            "monthly_trend_chart": [{"month": int(row[0]), "value": row[1]} for row in monthly_rows],
        }
