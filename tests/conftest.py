import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repository import InMemoryTaskRepository


@pytest.fixture
def repository() -> InMemoryTaskRepository:
    return InMemoryTaskRepository()


@pytest.fixture
def client(repository: InMemoryTaskRepository) -> TestClient:
    return TestClient(create_app(repository))
