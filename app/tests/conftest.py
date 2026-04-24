"""
app/tests/conftest.py
Shared pytest fixtures for API testing.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    """
    Create a TestClient for the FastAPI app.
    The lifespan (NLTK download + model load) runs during this fixture setup.
    """
    with TestClient(app) as c:
        yield c
