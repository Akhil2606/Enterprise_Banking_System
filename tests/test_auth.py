from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_swagger_available():

    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_available():

    response = client.get("/openapi.json")

    assert response.status_code == 200