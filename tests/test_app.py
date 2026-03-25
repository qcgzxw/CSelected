from app import create_app


def test_create_app_uses_testing_config():
    app = create_app("app.config.TestingConfig")

    assert app.testing is True


def test_create_app_registers_supported_blueprints_only():
    app = create_app("app.config.TestingConfig")

    assert set(app.blueprints) == {
        "routers_v2",
        "brands_v2",
        "cpus_v2",
        "rankings_v2",
        "docs_v2",
        "meta_v2",
    }


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"item": {"status": "ok"}}
