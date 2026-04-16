import io
import os
import sys

import pytest


BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app
from config import TestConfig
from extensions import db
from models import LeaveBalance, User


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True

    with app.app_context():
        db.drop_all()
        db.create_all()
        from app import seed_default_admin

        seed_default_admin(app)
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client, identifier, password):
    response = client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )
    return response.get_json()["access_token"]


@pytest.fixture()
def admin_token(client):
    return _login(client, "admin@company.com", "Admin@123")


@pytest.fixture()
def employee(app):
    # The `app` fixture keeps an app context alive for the duration of the test run.
    # Avoid creating a nested context, otherwise SQLAlchemy objects become detached.
    user = User(
        name="John Doe",
        email="john@company.com",
        role="employee",
        employee_id="EMP1001",
        department="Engineering",
        phone="9999999999",
        must_change_password=False,
        is_active=True,
    )
    user.set_password("EMP1001")
    db.session.add(user)
    db.session.flush()
    db.session.add(LeaveBalance(user_id=user.id, casual=12, sick=8, paid=15))
    db.session.commit()
    return user


@pytest.fixture()
def employee_token(client, employee):
    return _login(client, employee.email, "EMP1001")
