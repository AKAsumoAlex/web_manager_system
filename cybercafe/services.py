import math
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import or_

from .extensions import db
from .models import Computer, Member, RechargeRecord, SessionRecord


def search_member(keyword):
    cleaned = (keyword or "").strip()
    if not cleaned:
        return None
    return Member.query.filter(
        or_(Member.phone == cleaned, Member.card_number == cleaned)
    ).first()


def calculate_minutes(start_time, end_time=None):
    end_time = end_time or datetime.utcnow()
    total_seconds = max((end_time - start_time).total_seconds(), 0)
    return max(int(total_seconds // 60), 1)


def calculate_amount(start_time, hourly_rate, end_time=None):
    minutes = calculate_minutes(start_time, end_time=end_time)
    hourly_rate = Decimal(hourly_rate)
    amount = (Decimal(minutes) / Decimal("60")) * hourly_rate
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def start_session(member, computer, operator):
    if not member or member.status != "active":
        raise ValueError("invalid_member")
    if computer.status != "idle":
        raise ValueError("computer_unavailable")

    active_session = SessionRecord.query.filter_by(computer_id=computer.id, status="active").first()
    if active_session:
        raise ValueError("computer_unavailable")

    record = SessionRecord(
        member=member,
        computer=computer,
        status="active",
        start_time=datetime.utcnow(),
        started_by=operator.id,
    )
    computer.status = "busy"
    db.session.add(record)
    db.session.commit()
    return record


def finish_session(record, operator):
    if record.status != "active":
        raise ValueError("invalid_session")

    amount_due = calculate_amount(record.start_time, record.computer.hourly_rate)
    if Decimal(record.member.balance) < amount_due:
        raise ValueError("insufficient_balance")

    record.member.balance = Decimal(record.member.balance) - amount_due
    record.amount_due = amount_due
    record.end_time = datetime.utcnow()
    record.status = "completed"
    record.ended_by = operator.id
    record.computer.status = "idle"
    db.session.commit()
    return record


def recharge_member(member, amount, operator, note="前台充值"):
    amount = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    member.balance = Decimal(member.balance) + amount
    db.session.add(
        RechargeRecord(member=member, operator=operator, amount=amount, note=note)
    )
    db.session.commit()


def get_dashboard_stats():
    today = datetime.utcnow().date()
    completed_today = SessionRecord.query.filter(
        SessionRecord.status == "completed",
        db.func.date(SessionRecord.end_time) == today,
    ).all()
    revenue = sum((Decimal(item.amount_due) for item in completed_today), Decimal("0.00"))
    return {
        "member_count": Member.query.count(),
        "active_sessions": SessionRecord.query.filter_by(status="active").count(),
        "today_sessions": SessionRecord.query.filter(
            db.func.date(SessionRecord.start_time) == today
        ).count(),
        "today_revenue": revenue.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        "idle_computers": Computer.query.filter_by(status="idle").count(),
        "busy_computers": Computer.query.filter_by(status="busy").count(),
        "fault_computers": Computer.query.filter_by(status="fault").count(),
    }


def list_orders():
    return SessionRecord.query.filter_by(status="completed").order_by(SessionRecord.end_time.desc()).all()
