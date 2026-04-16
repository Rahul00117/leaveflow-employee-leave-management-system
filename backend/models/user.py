from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="employee")
    employee_id = db.Column(db.String(20), nullable=True, unique=True, index=True)
    department = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    joining_date = db.Column(db.Date, nullable=True)
    photo_path = db.Column(db.String(255), nullable=True)
    must_change_password = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    leave_balance = db.relationship(
        "LeaveBalance",
        backref="user",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    leave_requests = db.relationship(
        "LeaveRequest",
        backref="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="desc(LeaveRequest.created_at)",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        balances = self.leave_balance.to_dict() if self.leave_balance else None
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "employee_id": self.employee_id,
            "department": self.department,
            "phone": self.phone,
            "joining_date": self.joining_date.isoformat() if self.joining_date else None,
            "photo_path": self.photo_path,
            "must_change_password": self.must_change_password,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "leave_balance": balances,
        }
