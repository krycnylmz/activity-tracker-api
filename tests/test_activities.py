def test_create_activity(authenticated_client):
    category_response = authenticated_client.post("/categories/", json={"name": "Running"})
    category_id = category_response.json()["id"]

    response = authenticated_client.post(
        "/activities/",
        json={
            "category_id": category_id,
            "title": "5km run",
            "duration_minutes": 30,
            "date": "2026-08-25T18:00:00",
            "notes": "test activity",
        },
    )
    assert response.status_code == 200
    assert response.json()["title"] == "5km run"


def test_list_activities(authenticated_client):
    category_response = authenticated_client.post("/categories/", json={"name": "Running"})
    category_id = category_response.json()["id"]

    authenticated_client.post(
        "/activities/",
        json={
            "category_id": category_id,
            "title": "5km run",
            "duration_minutes": 30,
            "date": "2026-08-25T18:00:00",
            "notes": "test activity",
        },
    )

    response = authenticated_client.get("/activities/")
    assert response.status_code == 200
    assert any(act["title"] == "5km run" for act in response.json())


def test_get_activity_by_id(authenticated_client):
    category_response = authenticated_client.post("/categories/", json={"name": "Running"})
    category_id = category_response.json()["id"]

    create_activity_response = authenticated_client.post(
        "/activities/",
        json={
            "category_id": category_id,
            "title": "5km run",
            "duration_minutes": 30,
            "date": "2026-08-25T18:00:00",
            "notes": "test activity",
        },
    )

    activity_id = create_activity_response.json()["id"]

    get_activity_by_id_response = authenticated_client.get(f"/activities/{activity_id}")
    assert get_activity_by_id_response.status_code == 200
    assert get_activity_by_id_response.json()["title"] == "5km run"


def test_create_activity_invalid_category(authenticated_client):

    response = authenticated_client.post(
        "/activities/",
        json={
            "category_id": 99999,
            "title": "5km run",
            "duration_minutes": 30,
            "date": "2026-08-25T18:00:00",
            "notes": "test activity",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"


def test_get_other_users_activity(client):
    # This is the only test that needs two different users.
    # I used the client fixture directly instead of complicating authenticated_client.

    # User A: register + login + creates a activity
    client.post(
        "/register",
        json={"email": "userA@test.com", "name": "Test User One", "password": "passA123"},
    )
    login_a = client.post(
        "/login",
        data={"username": "userA@test.com", "name": "Test User Two", "password": "passA123"},
    )
    token_a = login_a.json()["access_token"]

    client.headers.update({"Authorization": f"Bearer {token_a}"})
    category_response = client.post("/categories/", json={"name": "Running"})
    category_id = category_response.json()["id"]
    activity_response = client.post(
        "/activities/",
        json={
            "category_id": category_id,
            "title": "5km run",
            "duration_minutes": 30,
            "date": "2026-08-25T18:00:00",
            "notes": "",
        },
    )

    activity_id = activity_response.json()["id"]

    # User B: register + login (different users)
    client.post(
        "/register", json={"email": "userB@test.com", "name": "Test User", "password": "passB123"}
    )
    login_b = client.post("/login", data={"username": "userB@test.com", "password": "passB123"})
    token_b = login_b.json()["access_token"]

    # Update User B header (Override User A token)
    client.headers.update({"Authorization": f"Bearer {token_b}"})

    # User B tries to reach User A's activities
    response = client.get(f"/activities/{activity_id}")
    assert response.status_code == 404
