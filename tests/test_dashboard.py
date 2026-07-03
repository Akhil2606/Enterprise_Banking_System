from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_admin_dashboard_requires_auth():

    response = client.get("/dashboard/admin")

    assert response.status_code in [401, 403]