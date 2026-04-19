def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert "网吧管理系统".encode("utf-8") in response.data


def test_home_redirects_to_login_when_logged_out(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
