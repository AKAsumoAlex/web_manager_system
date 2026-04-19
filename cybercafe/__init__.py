from flask import Flask, redirect, url_for

from config import Config

from .admin import admin_bp
from .auth import auth_bp
from .cashier import cashier_bp
from .extensions import db, login_manager
from .models import User
from .seeds import seed_demo_data


def create_app(test_config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    register_extensions(app)
    register_blueprints(app)
    register_routes(app)

    with app.app_context():
        db.create_all()
        seed_demo_data()

    return app


def register_extensions(app):
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "请先登录系统。"
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(cashier_bp)


def register_routes(app):
    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

