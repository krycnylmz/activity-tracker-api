def test_register_success(client):
    response = client.post(
        "/register", json={"email": "testuser@test.com", "password": "testpass123"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "testuser@test.com"


def test_register_duplicate_email(client):
    client.post("/register", json={"email": "dup@test.com", "password": "pass123"})
    response = client.post("/register", json={"email": "dup@test.com", "password": "pass123"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_login_success(client):
    client.post("/register", json={"email": "logintest@test.com", "password": "testpass"})
    response = client.post(
        "/login", data={"username": "logintest@test.com", "password": "testpass"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    client.post("/register", json={"email": "logintest@test.com", "password": "testpass"})
    response = client.post(
        "/login", data={"username": "logintest@test.com", "password": "wrongpass"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_nonexistent_email(client):
    response = client.post("/login", data={"username": "nobody@test.com", "password": "testpass"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"
