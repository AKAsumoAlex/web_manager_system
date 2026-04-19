from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .models import User


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect_after_login(current_user)

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f"欢迎回来，{user.display_name}。", "success")
            return redirect_after_login(user)
        flash("账号或密码错误。", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("你已退出登录。", "info")
    return redirect(url_for("auth.login"))


def redirect_after_login(user):
    if user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("cashier.dashboard"))
