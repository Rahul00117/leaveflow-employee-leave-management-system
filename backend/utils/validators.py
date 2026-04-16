from datetime import datetime
from re import match


VALID_LEAVE_TYPES = {"casual", "sick", "paid"}


def parse_date(value, field_name):
    if not value:
        raise ValueError(f"{field_name} is required.")
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{field_name} must be in YYYY-MM-DD format.") from exc


def validate_email(email):
    if not email:
        raise ValueError("Email is required.")
    if not match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise ValueError("Email is invalid.")
    return email.strip().lower()


def validate_password(password):
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    return password


def validate_leave_type(leave_type):
    normalized = (leave_type or "").strip().lower()
    if normalized not in VALID_LEAVE_TYPES:
        raise ValueError("Leave type must be casual, sick, or paid.")
    return normalized
