from fastapi.testclient import TestClient

from app.presentation.test import test_api

client = TestClient(test_api)


def test_hello_world():
    response = client.get("/")
    assert response.status_code == 200
    assert response.text == '"hello world"'
