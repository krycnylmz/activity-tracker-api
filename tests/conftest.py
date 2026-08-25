import os
import pytest
from fastapi.testclient import TestClient
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db,Base


load_dotenv()  # reads the .env file and loads variables into the environment

DATABASE_URL = os.getenv("TEST_DATABASE_URL")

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