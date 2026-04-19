from flask import Blueprint, flash, redirect, render_template, request, url_for

from .decorators import roles_required
from .extensions import db
from .models import Computer, Member, RechargeRecord, SessionRecord, User
from .services import get_dashboard_stats, list_orders


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@roles_required("admin")
def dashboard():
    stats = get_dashboard_stats()
    recent_orders = list_orders()[:5]
    return render_template("admin/dashboard.html", stats=stats, recent_orders=recent_orders)


@admin_bp.route("/members")
@roles_required("admin")
def members():
    keyword = request.args.get("keyword", "").strip()
    query = Member.query.order_by(Member.created_at.desc())
    if keyword:
        query = query.filter(
            db.or_(Member.phone.contains(keyword), Member.card_number.contains(keyword), Member.name.contains(keyword))
        )
    return render_template("admin/members.html", members=query.all(), keyword=keyword)


@admin_bp.route("/computers")
@roles_required("admin")
def computers():
    return render_template(
        "admin/computers.html",
        computers=Computer.query.order_by(Computer.id.asc()).all(),
    )


@admin_bp.route("/computers/<int:computer_id>/status", methods=["POST"])
@roles_required("admin")
def update_computer_status(computer_id):
    computer = db.session.get(Computer, computer_id)
    status = request.form.get("status", "idle")
    if computer:
        computer.status = status
        db.session.commit()
        flash(f"{computer.name} 状态已更新。", "success")
    return redirect(url_for("admin.computers"))


@admin_bp.route("/orders")
@roles_required("admin")
def orders():
    return render_template("admin/orders.html", orders=list_orders())


@admin_bp.route("/reports")
@roles_required("admin")
def reports():
    stats = get_dashboard_stats()
    recharges = RechargeRecord.query.order_by(RechargeRecord.created_at.desc()).limit(10).all()
    return render_template("admin/reports.html", stats=stats, recharges=recharges)


@admin_bp.route("/users")
@roles_required("admin")
def users():
    return render_template("admin/users.html", users=User.query.order_by(User.id.asc()).all())
