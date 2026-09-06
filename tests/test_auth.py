from tests.conftest import register_user


def test_register_success(client):
    response = register_user(
        client, email="testuser@test.com", name="Test User", password="testpass123"
    )
    assert response.status_code == 200
    assert response.json()["email"] == "testuser@test.com"


def test_register_duplicate_email(client):
    register_user(client, email="dup@test.com", name="Test User")
    response = register_user(client, email="dup@test.com", name="Test User Dup")
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_login_success(client):
    register_user(client, email="logintest@test.com", name="Test User", password="testpass")
    response = client.post(
        "/login", data={"username": "logintest@test.com", "password": "testpass"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    register_user(client, email="logintest@test.com", name="Test User", password="testpass")
    response = client.post(
        "/login", data={"username": "logintest@test.com", "password": "wrongpass"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_nonexistent_email(client):
    response = client.post("/login", data={"username": "nobody@test.com", "password": "testpass"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"
