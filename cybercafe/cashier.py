from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import roles_required
from .extensions import db
from .models import Computer, Member, SessionRecord
from .services import (
    calculate_amount,
    finish_session,
    recharge_member,
    search_member,
    start_session,
)


cashier_bp = Blueprint("cashier", __name__, url_prefix="/cashier")


@cashier_bp.route("")
@cashier_bp.route("/")
@roles_required("admin", "cashier")
def dashboard():
    active_sessions = SessionRecord.query.filter_by(status="active").order_by(SessionRecord.start_time.asc()).all()
    idle_computers = Computer.query.filter_by(status="idle").order_by(Computer.id.asc()).all()
    members = Member.query.order_by(Member.id.asc()).limit(8).all()
    session_amounts = {session.id: calculate_amount(session.start_time, session.computer.hourly_rate) for session in active_sessions}
    return render_template(
        "cashier/dashboard.html",
        active_sessions=active_sessions,
        idle_computers=idle_computers,
        members=members,
        session_amounts=session_amounts,
    )


@cashier_bp.route("/checkin", methods=["POST"])
@roles_required("admin", "cashier")
def checkin():
    member_keyword = request.form.get("member_keyword", "")
    computer_id = int(request.form.get("computer_id", "0"))
    member = search_member(member_keyword)
    computer = db.session.get(Computer, computer_id)

    try:
        if not computer:
            raise ValueError("computer_unavailable")
        record = start_session(member, computer, current_user)
        flash(f"{record.member.name} 正在上机，终端 {record.computer.name} 已开台。", "success")
    except ValueError as exc:
        error_map = {
            "invalid_member": "未找到有效会员，无法开机。",
            "computer_unavailable": "当前终端不可用，请选择空闲终端。",
        }
        flash(error_map.get(str(exc), "开机失败。"), "danger")
    return redirect(url_for("cashier.dashboard"))


@cashier_bp.route("/checkout/<int:session_id>", methods=["POST"])
@roles_required("admin", "cashier")
def checkout(session_id):
    record = db.session.get(SessionRecord, session_id)
    if not record:
        flash("未找到上机会话。", "danger")
        return redirect(url_for("cashier.dashboard"))

    try:
        finish_session(record, current_user)
        flash(f"{record.member.name} 已结算，消费 {record.amount_due} 元。", "success")
    except ValueError as exc:
        error_map = {
            "insufficient_balance": "会员余额不足，请先充值。",
            "invalid_session": "该会话无法结算。",
        }
        flash(error_map.get(str(exc), "结算失败。"), "danger")
    return redirect(url_for("cashier.dashboard"))


@cashier_bp.route("/recharge", methods=["POST"])
@roles_required("admin", "cashier")
def recharge():
    member_id = int(request.form.get("member_id", "0"))
    amount = request.form.get("amount", "0")
    member = db.session.get(Member, member_id)
    if not member:
        flash("会员不存在。", "danger")
        return redirect(url_for("cashier.dashboard"))

    recharge_member(member, amount, current_user)
    flash(f"{member.name} 充值成功。", "success")
    return redirect(url_for("cashier.dashboard"))
