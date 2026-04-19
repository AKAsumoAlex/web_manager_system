def test_admin_can_search_member_by_phone(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/members?keyword=13800000001")
    assert response.status_code == 200
    assert "张三".encode("utf-8") in response.data


def test_admin_can_mark_computer_faulty(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.post(
        "/admin/computers/1/status",
        data={"status": "fault"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "故障".encode("utf-8") in response.data
