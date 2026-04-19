from cybercafe.extensions import db
from cybercafe.models import Member


def test_cashier_can_recharge_member_balance(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.post(
        "/cashier/recharge",
        data={"member_id": "1", "amount": "50"},
        follow_redirects=True,
    )
    assert response.status_code == 200

    with app.app_context():
        member = db.session.get(Member, 1)
        assert round(float(member.balance), 2) == 150.00


def test_admin_reports_page_loads(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/reports")
    assert response.status_code == 200
    assert "营业统计".encode("utf-8") in response.data
