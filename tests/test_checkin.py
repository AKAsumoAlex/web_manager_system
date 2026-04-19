from cybercafe.models import SessionRecord


def test_cashier_can_start_session_for_idle_computer(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.post(
        "/cashier/checkin",
        data={"member_keyword": "13800000001", "computer_id": "1"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "正在上机".encode("utf-8") in response.data

    with app.app_context():
        session = SessionRecord.query.filter_by(status="active").first()
        assert session is not None
        assert session.computer.status == "busy"
