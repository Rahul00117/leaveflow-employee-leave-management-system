from datetime import datetime
from io import BytesIO, StringIO

import pandas as pd

from models import LeaveRequest, User


class ExportService:
    @staticmethod
    def _filename(prefix, extension):
        return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{extension}"

    @staticmethod
    def _employee_rows(user):
        rows = []
        for leave in user.leave_requests:
            rows.append(
                {
                    "Employee ID": user.employee_id,
                    "Name": user.name,
                    "Email": user.email,
                    "Department": user.department,
                    "Leave Type": leave.leave_type,
                    "Start Date": leave.start_date.isoformat(),
                    "End Date": leave.end_date.isoformat(),
                    "Days": leave.total_days,
                    "Status": leave.status,
                    "Admin Comment": leave.admin_comment or "",
                    "Reason": leave.reason,
                }
            )
        if not rows:
            rows.append(
                {
                    "Employee ID": user.employee_id,
                    "Name": user.name,
                    "Email": user.email,
                    "Department": user.department,
                    "Leave Type": "",
                    "Start Date": "",
                    "End Date": "",
                    "Days": "",
                    "Status": "",
                    "Admin Comment": "",
                    "Reason": "",
                }
            )
        return rows

    @staticmethod
    def export_employee(user, fmt):
        history_df = pd.DataFrame(ExportService._employee_rows(user))
        summary_df = pd.DataFrame(
            [
                {
                    "Employee ID": user.employee_id,
                    "Name": user.name,
                    "Email": user.email,
                    "Department": user.department,
                    "Phone": user.phone,
                    "Joining Date": user.joining_date.isoformat() if user.joining_date else "",
                    "Casual Balance": user.leave_balance.casual,
                    "Sick Balance": user.leave_balance.sick,
                    "Paid Balance": user.leave_balance.paid,
                    "Monthly Leaves": len(
                        [
                            leave
                            for leave in user.leave_requests
                            if leave.start_date.month == datetime.now().month and leave.status == "approved"
                        ]
                    ),
                    "Yearly Leaves": len(
                        [
                            leave
                            for leave in user.leave_requests
                            if leave.start_date.year == datetime.now().year and leave.status == "approved"
                        ]
                    ),
                }
            ]
        )
        return ExportService._build_file(
            {"Profile Summary": summary_df, "Leave History": history_df},
            f"employee_{user.employee_id}",
            fmt,
        )

    @staticmethod
    def export_all(fmt):
        users = User.query.filter_by(role="employee").all()
        rows = []
        for user in users:
            approved = [leave for leave in user.leave_requests if leave.status == "approved"]
            rows.append(
                {
                    "Employee ID": user.employee_id,
                    "Name": user.name,
                    "Email": user.email,
                    "Department": user.department,
                    "Phone": user.phone,
                    "Status": "Active" if user.is_active else "Inactive",
                    "Joining Date": user.joining_date.isoformat() if user.joining_date else "",
                    "Casual Balance": user.leave_balance.casual if user.leave_balance else 0,
                    "Sick Balance": user.leave_balance.sick if user.leave_balance else 0,
                    "Paid Balance": user.leave_balance.paid if user.leave_balance else 0,
                    "Total Approved Leaves": len(approved),
                    "Pending Requests": len([leave for leave in user.leave_requests if leave.status == "pending"]),
                }
            )

        summary_df = pd.DataFrame(rows)
        leaves_df = pd.DataFrame(
            [
                {
                    "Employee ID": leave.user.employee_id,
                    "Name": leave.user.name,
                    "Leave Type": leave.leave_type,
                    "Start Date": leave.start_date.isoformat(),
                    "End Date": leave.end_date.isoformat(),
                    "Days": leave.total_days,
                    "Status": leave.status,
                }
                for leave in LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all()
            ]
        )
        return ExportService._build_file(
            {"Employees Summary": summary_df, "Leave Requests": leaves_df},
            "employees_summary",
            fmt,
        )

    @staticmethod
    def _build_file(dataframes, prefix, fmt):
        fmt = (fmt or "csv").lower()
        if fmt == "excel":
            output = BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                for sheet_name, dataframe in dataframes.items():
                    dataframe.to_excel(writer, sheet_name=sheet_name[:31], index=False)
            return output.getvalue(), ExportService._filename(prefix, "xlsx"), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        csv_buffer = StringIO()
        first_sheet = next(iter(dataframes.values()))
        first_sheet.to_csv(csv_buffer, index=False)
        return csv_buffer.getvalue().encode("utf-8"), ExportService._filename(prefix, "csv"), "text/csv"
