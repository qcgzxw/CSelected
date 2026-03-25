def test_missing_router_returns_standard_error_shape(client, db_session):
    response = client.get("/api/routers/not-found")

    assert response.status_code == 404
    data = response.get_json()
    assert data["error"]["code"] == "NOT_FOUND"
    assert "message" in data["error"]


def test_missing_cpu_returns_standard_error_shape(client, db_session):
    response = client.get("/api/cpus/not-found")

    assert response.status_code == 404
    data = response.get_json()
    assert data["error"]["code"] == "NOT_FOUND"
