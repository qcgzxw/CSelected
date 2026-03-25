from app import create_app


def test_create_app_uses_testing_config():
    app = create_app("app.config.TestingConfig")

    assert app.testing is True


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"item": {"status": "ok"}}
