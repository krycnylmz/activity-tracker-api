import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

load_dotenv()  # reads the .env file and loads variables into the environment

DATABASE_URL = os.getenv("TEST_DATABASE_URL")
os.environ["TESTING"] = "true"

# explains how Python connect to the PostgreSQL
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


@pytest.fixture
def test_db():
    connection = engine.connect()
    transaction = connection.begin()
    db = SessionLocal(bind=connection)
    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(test_db):
    """Creates TestClient and overrides dependencies securely"""
    app.dependency_overrides[get_db] = lambda: test_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def authenticated_client(client):
    """Registers a new user then log in. Updates client's token and return updated client"""
    client.post(
        "/register",
        json={"email": "testuser@gmail.com", "name": "Test User", "password": "testpass"},
    )
    login = client.post("/login", data={"username": "testuser@gmail.com", "password": "testpass"})
    token = login.json()["access_token"]
    token_type = login.json()["token_type"]
    client.headers.update({"Authorization": f"{token_type} {token}"})
    return client


def register_user(client, email="testuser@test.com", name="Test User", password="testpass123"):
    return client.post("/register", json={"email": email, "name": name, "password": password})
