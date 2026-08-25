def test_register_success(client):
    response = client.post("/register", json={
        "email": "testuser@test.com",
        "password": "testpass123"
    })
    assert response.status_code == 200
    assert response.json()["email"] == "testuser@test.com"
    
def test_register_duplicate_email(client):
    client.post("/register", json={"email": "dup@test.com", "password": "pass123"})
    response = client.post("/register", json={"email": "dup@test.com", "password": "pass123"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"