from datetime import datetime, timedelta

from cybercafe.extensions import db
from cybercafe.models import Computer, Member, SessionRecord


def test_checkout_deducts_member_balance_and_releases_computer(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    client.post(
        "/cashier/checkin",
        data={"member_keyword": "13800000001", "computer_id": "1"},
    )

    with app.app_context():
        session = SessionRecord.query.filter_by(status="active").first()
        session.start_time = datetime.utcnow() - timedelta(minutes=90)
        db.session.commit()

    response = client.post("/cashier/checkout/1", follow_redirects=True)
    assert response.status_code == 200
    assert "已结算".encode("utf-8") in response.data

    with app.app_context():
        member = Member.query.filter_by(phone="13800000001").first()
        computer = db.session.get(Computer, 1)
        session = db.session.get(SessionRecord, 1)
        assert round(float(session.amount_due), 2) == 12.00
        assert round(float(member.balance), 2) == 88.00
        assert computer.status == "idle"
        assert session.status == "completed"
