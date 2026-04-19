from decimal import Decimal

from .extensions import db
from .models import Computer, Member, User


def seed_demo_data():
    create_default_users()
    create_default_members()
    create_default_computers()


def create_default_users():
    defaults = [
        ("admin", "admin123", "admin", "系统管理员"),
        ("cashier", "cashier123", "cashier", "前台收银员"),
    ]
    for username, password, role, display_name in defaults:
        user = User.query.filter_by(username=username).first()
        if not user:
            user = User(
                username=username,
                role=role,
                display_name=display_name,
            )
            user.set_password(password)
            db.session.add(user)
    db.session.commit()


def create_default_members():
    defaults = [
        {
            "name": "张三",
            "phone": "13800000001",
            "card_number": "VIP1001",
            "balance": Decimal("100.00"),
        },
        {
            "name": "李四",
            "phone": "13800000002",
            "card_number": "VIP1002",
            "balance": Decimal("68.50"),
        },
        {
            "name": "王五",
            "phone": "13800000003",
            "card_number": "VIP1003",
            "balance": Decimal("35.00"),
        },
    ]
    for item in defaults:
        if not Member.query.filter_by(phone=item["phone"]).first():
            db.session.add(Member(**item))
    db.session.commit()


def create_default_computers():
    defaults = [
        {"name": "PC-01", "area": "A区", "hourly_rate": Decimal("8.00"), "status": "idle"},
        {"name": "PC-02", "area": "A区", "hourly_rate": Decimal("8.00"), "status": "idle"},
        {"name": "PC-03", "area": "B区", "hourly_rate": Decimal("10.00"), "status": "idle"},
        {"name": "PC-04", "area": "包间", "hourly_rate": Decimal("12.00"), "status": "fault"},
    ]
    for item in defaults:
        if not Computer.query.filter_by(name=item["name"]).first():
            db.session.add(Computer(**item))
    db.session.commit()
