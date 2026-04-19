def test_full_cashier_flow(client):
    login = client.post(
        "/login",
        data={"username": "cashier", "password": "cashier123"},
        follow_redirects=True,
    )
    assert login.status_code == 200

    checkin = client.post(
        "/cashier/checkin",
        data={"member_keyword": "13800000001", "computer_id": "1"},
        follow_redirects=True,
    )
    assert "正在上机".encode("utf-8") in checkin.data

    session_page = client.get("/cashier")
    assert "当前在机".encode("utf-8") in session_page.data
