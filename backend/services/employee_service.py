from sqlalchemy import func

from extensions import db
from models import LeaveBalance, LeaveRequest, User
from utils.file_uploads import save_image
from utils.validators import parse_date, validate_email


class EmployeeService:
    DEFAULT_BALANCES = {"casual": 12, "sick": 8, "paid": 15}

    @staticmethod
    def _generate_employee_id():
        # Generate EMP1001, EMP1002, ... based on the maximum numeric suffix currently in use.
        # This avoids collisions when rows are deleted or ids are not strictly sequential.
        max_num = 1000
        candidates = User.query.filter(User.employee_id.isnot(None)).filter(User.employee_id.like("EMP%")).all()
        for u in candidates:
            raw = (u.employee_id or "").upper().replace("EMP", "", 1)
            if raw.isdigit():
                max_num = max(max_num, int(raw))
        return f"EMP{max_num + 1}"

    @staticmethod
    def create_employee(data, photo, config):
        email = validate_email(data.get("email"))
        if User.query.filter_by(email=email).first():
            raise ValueError("Email already exists.")

        name = (data.get("name") or "").strip()
        department = (data.get("department") or "").strip()
        phone = (data.get("phone") or "").strip()
        joining_date_raw = data.get("joining_date")

        if not name:
            raise ValueError("Name is required.")
        if not department:
            raise ValueError("Department is required.")
        if not phone:
            raise ValueError("Phone is required.")

        employee_id = EmployeeService._generate_employee_id()
        photo_path = (
            save_image(photo, config["UPLOAD_FOLDER"], config["ALLOWED_IMAGE_EXTENSIONS"]) if photo else None
        )

        user = User(
            name=name,
            email=email,
            role="employee",
            employee_id=employee_id,
            department=department,
            phone=phone,
            joining_date=parse_date(joining_date_raw, "Joining date"),
            photo_path=photo_path,
            must_change_password=True,
            is_active=True,
        )

        user.set_password(employee_id)
        db.session.add(user)
        db.session.flush()

        balance = LeaveBalance(user_id=user.id, **EmployeeService.DEFAULT_BALANCES)
        db.session.add(balance)
        db.session.commit()
        return user

    @staticmethod
    def update_employee(user, data, photo, config):
        email = validate_email(data.get("email"))
        existing = User.query.filter(User.email == email, User.id != user.id).first()
        if existing:
            raise ValueError("Email already exists.")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("Name is required.")

        user.name = name
        user.email = email
        user.department = (data.get("department") or "").strip()
        user.phone = (data.get("phone") or "").strip()

        joining_date_raw = data.get("joining_date")
        if joining_date_raw:
            user.joining_date = parse_date(joining_date_raw, "Joining date")

        user.is_active = str(data.get("is_active", "true")).lower() == "true"

        new_photo = (
            save_image(photo, config["UPLOAD_FOLDER"], config["ALLOWED_IMAGE_EXTENSIONS"]) if photo else None
        )
        if new_photo:
            user.photo_path = new_photo

        db.session.commit()
        return user

    @staticmethod
    def reset_password(user):
        if not user.employee_id:
            raise ValueError("Admin password reset is not supported here.")
        user.set_password(user.employee_id)
        user.must_change_password = True
        db.session.commit()

    @staticmethod
    def delete_employee(user):
        db.session.delete(user)
        db.session.commit()

    @staticmethod
    def list_employees(params):
        query = User.query.filter_by(role="employee")

        search = (params.get("search") or "").strip()
        department = (params.get("department") or "").strip()
        status = (params.get("status") or "").strip()
        sort_by = params.get("sort_by") or "created_at"
        sort_dir = params.get("sort_dir") or "desc"
        page = max(int(params.get("page", 1)), 1)
        per_page = min(max(int(params.get("per_page", 10)), 1), 100)

        if search:
            like = f"%{search}%"
            query = query.filter(
                (User.name.ilike(like))
                | (User.email.ilike(like))
                | (User.employee_id.ilike(like))
                | (User.department.ilike(like))
            )
        if department:
            query = query.filter(User.department == department)
        if status == "active":
            query = query.filter(User.is_active.is_(True))
        elif status == "inactive":
            query = query.filter(User.is_active.is_(False))

        sort_map = {
            "name": User.name,
            "email": User.email,
            "department": User.department,
            "joining_date": User.joining_date,
            "created_at": User.created_at,
        }
        sort_column = sort_map.get(sort_by, User.created_at)
        query = query.order_by(sort_column.asc() if sort_dir == "asc" else sort_column.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        current_month = func.strftime("%m", LeaveRequest.start_date)
        current_year = func.strftime("%Y", LeaveRequest.start_date)

        items = []
        for user in pagination.items:
            month_count = (
                LeaveRequest.query.filter_by(user_id=user.id, status="approved")
                .filter(current_month == func.strftime("%m", func.current_date()))
                .count()
            )
            year_count = (
                LeaveRequest.query.filter_by(user_id=user.id, status="approved")
                .filter(current_year == func.strftime("%Y", func.current_date()))
                .count()
            )
            payload = user.to_dict()
            payload["leaves_this_month"] = month_count
            payload["leaves_this_year"] = year_count
            items.append(payload)

        return {
            "items": items,
            "page": pagination.page,
            "pages": pagination.pages,
            "total": pagination.total,
        }
