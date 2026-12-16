import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import employee_service


@pytest.fixture
def client():
    employee_service.reset()
    with TestClient(app) as c:
        yield c
    employee_service.reset()
