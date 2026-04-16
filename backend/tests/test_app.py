from datetime import date, timedelta

from extensions import db
from models import LeaveRequest, User


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}

def login_for_test(client, identifier, password):
    response = client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )
    assert response.status_code == 200
    return response.get_json()["access_token"]


def test_default_admin_auto_created(app):
    with app.app_context():
        admin = User.query.filter_by(email="admin@company.com").first()
        assert admin is not None
        assert admin.role == "admin"
        assert admin.name == "Super Admin"


def test_login_success(client):
    response = client.post(
        "/api/auth/login",
        json={"identifier": "admin@company.com", "password": "Admin@123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.get_json()


def test_create_employee(client, admin_token):
    response = client.post(
        "/api/admin/employees",
        headers=auth_header(admin_token),
        data={
            "name": "Alice Smith",
            "email": "alice@company.com",
            "department": "HR",
            "phone": "1234567890",
            "joining_date": "2024-01-15",
        },
        content_type="multipart/form-data",
    )
    body = response.get_json()
    assert response.status_code == 201
    assert body["user"]["employee_id"].startswith("EMP")
    assert body["user"]["must_change_password"] is True


def test_duplicate_email_rejected(client, admin_token):
    client.post(
        "/api/admin/employees",
        headers=auth_header(admin_token),
        data={
            "name": "Alice Smith",
            "email": "alice@company.com",
            "department": "HR",
            "phone": "1234567890",
            "joining_date": "2024-01-15",
        },
        content_type="multipart/form-data",
    )
    response = client.post(
        "/api/admin/employees",
        headers=auth_header(admin_token),
        data={
            "name": "Another Alice",
            "email": "alice@company.com",
            "department": "Finance",
            "phone": "1234567890",
            "joining_date": "2024-02-10",
        },
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert response.get_json()["message"] == "Email already exists."


def test_apply_leave(client, employee_token):
    today = date.today()
    response = client.post(
        "/api/leaves/apply",
        headers=auth_header(employee_token),
        json={
            "leave_type": "casual",
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=1)).isoformat(),
            "reason": "Family event",
        },
    )
    assert response.status_code == 201
    assert response.get_json()["leave"]["status"] == "pending"


def test_invalid_dates_rejected(client, employee_token):
    today = date.today()
    response = client.post(
        "/api/leaves/apply",
        headers=auth_header(employee_token),
        json={
            "leave_type": "casual",
            "start_date": today.isoformat(),
            "end_date": (today - timedelta(days=1)).isoformat(),
            "reason": "Invalid leave",
        },
    )
    assert response.status_code == 400
    assert "End date cannot be before start date." in response.get_json()["message"]


def test_overlap_leave_rejected(client, employee_token):
    today = date.today()
    payload = {
        "leave_type": "casual",
        "start_date": today.isoformat(),
        "end_date": (today + timedelta(days=2)).isoformat(),
        "reason": "Trip",
    }
    first = client.post("/api/leaves/apply", headers=auth_header(employee_token), json=payload)
    second = client.post("/api/leaves/apply", headers=auth_header(employee_token), json=payload)
    assert first.status_code == 201
    assert second.status_code == 400
    assert second.get_json()["message"] == "Overlapping leave request already exists."


def test_approve_flow(client, app, admin_token, employee_token, employee):
    today = date.today()
    create_response = client.post(
        "/api/leaves/apply",
        headers=auth_header(employee_token),
        json={
            "leave_type": "paid",
            "start_date": today.isoformat(),
            "end_date": today.isoformat(),
            "reason": "Travel",
        },
    )
    leave_id = create_response.get_json()["leave"]["id"]
    response = client.put(
        f"/api/admin/leaves/{leave_id}/approve",
        headers=auth_header(admin_token),
        json={"admin_comment": "Approved"},
    )
    assert response.status_code == 200
    with app.app_context():
        refreshed = User.query.filter_by(email=employee.email).first()
        assert refreshed.leave_balance.paid == 14
        leave = LeaveRequest.query.get(leave_id)
        assert leave.status == "approved"


def test_password_change_required_blocks_other_endpoints(client, app, employee):
    # Create a new employee that still must change password.
    with app.app_context():
        from extensions import db
        user = User.query.filter_by(email="john@company.com").first()
        user.must_change_password = True
        db.session.commit()

    token = login_for_test(client, "john@company.com", "EMP1001")

    today = date.today()
    response = client.post(
        "/api/leaves/apply",
        headers=auth_header(token),
        json={
            "leave_type": "casual",
            "start_date": today.isoformat(),
            "end_date": today.isoformat(),
            "reason": "Must change password first",
        },
    )
    assert response.status_code == 403
    assert response.get_json()["message"] == "Password change required."

    response2 = client.post(
        "/api/auth/change-password",
        headers=auth_header(token),
        json={"current_password": "EMP1001", "new_password": "NewPass@123"},
    )
    assert response2.status_code == 200

    response3 = client.post(
        "/api/leaves/apply",
        headers=auth_header(token),
        json={
            "leave_type": "casual",
            "start_date": today.isoformat(),
            "end_date": today.isoformat(),
            "reason": "Now allowed",
        },
    )
    assert response3.status_code == 201


def test_export_apis(client, admin_token, employee):
    single = client.get(
        f"/api/admin/export/employee/{employee.id}",
        headers=auth_header(admin_token),
        query_string={"format": "csv"},
    )
    all_export = client.get(
        "/api/admin/export/all",
        headers=auth_header(admin_token),
        query_string={"format": "csv"},
    )
    assert single.status_code == 200
    assert all_export.status_code == 200
    assert "text/csv" in single.headers["Content-Type"]
    assert "text/csv" in all_export.headers["Content-Type"]


def test_unauthorized_access_blocked(client, employee_token):
    response = client.get("/api/admin/dashboard", headers=auth_header(employee_token))
    assert response.status_code == 403
