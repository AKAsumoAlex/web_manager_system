def test_cashier_can_login(client):
    response = client.post(
        "/login",
        data={"username": "cashier", "password": "cashier123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "前台工作台".encode("utf-8") in response.data


def test_cashier_cannot_open_admin_user_page(client):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.get("/admin/users")
    assert response.status_code == 403
