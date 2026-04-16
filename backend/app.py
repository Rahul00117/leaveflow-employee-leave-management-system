import os

from flask import Flask, jsonify, send_from_directory

from config import Config
from extensions import cors, db, jwt, migrate
from models import LeaveBalance, User
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.employee import employee_bp


def seed_default_admin(app):
    admin = User.query.filter_by(email=app.config["DEFAULT_ADMIN_EMAIL"]).first()
    if admin:
        return

    admin = User(
        name=app.config["DEFAULT_ADMIN_NAME"],
        email=app.config["DEFAULT_ADMIN_EMAIL"],
        role="admin",
        employee_id="ADMIN001",
        must_change_password=False,
        is_active=True,
    )
    admin.set_password(app.config["DEFAULT_ADMIN_PASSWORD"])
    db.session.add(admin)
    db.session.flush()
    db.session.add(LeaveBalance(user_id=admin.id, casual=0, sick=0, paid=0))
    db.session.commit()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": "*"}},
        allow_headers=["Authorization", "authorization", "Content-Type"],
    )

    # Flask-JWT-Extended expects the token in the Authorization header by default.
    # This makes protected API calls work consistently in browsers (CORS preflight + custom header).
    app.config.setdefault("JWT_TOKEN_LOCATION", ["headers"])
    app.config.setdefault("JWT_HEADER_NAME", "Authorization")

    @jwt.unauthorized_loader
    def unauthorized(_err):
        return jsonify({"message": "Missing or invalid token."}), 401

    @jwt.invalid_token_loader
    def invalid_token(_err):
        return jsonify({"message": "Invalid token."}), 401

    @jwt.expired_token_loader
    def expired_token(_jwt_header, _jwt_payload):
        return jsonify({"message": "Token expired."}), 401

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(employee_bp)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.errorhandler(413)
    def request_entity_too_large(_err):
        return jsonify({"message": "File upload too large. Max size is 2MB."}), 413

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"message": "Not found."}), 404

    with app.app_context():
        db.create_all()
        seed_default_admin(app)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
