def test_admin_dashboard_shows_seed_summary(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/dashboard")
    assert response.status_code == 200
    assert "今日营业额".encode("utf-8") in response.data
    assert "当前在机人数".encode("utf-8") in response.data
