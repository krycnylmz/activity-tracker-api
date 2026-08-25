def test_create_category(authenticated_client):
    response = authenticated_client.post("/categories/", json={"name": "Running"})
    assert response.status_code == 200
    assert response.json()["name"] == "Running"


def test_list_categories(authenticated_client):
    response = authenticated_client.post("/categories/", json={"name": "Running"})
    response = authenticated_client.get("/categories/")
    assert response.status_code == 200
    assert any(cat["name"] == "Running" for cat in response.json())


def test_create_duplicate_category(authenticated_client):
    authenticated_client.post("/categories/", json={"name": "Running"})
    duplicated_category_response = authenticated_client.post(
        "/categories/", json={"name": "Running"}
    )
    assert duplicated_category_response.status_code == 400
    assert duplicated_category_response.json()["detail"] == "Category already registered"
