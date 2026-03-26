def test_missing_router_returns_standard_error_shape(client, db_session):
    response = client.get("/api/routers/not-found")

    assert response.status_code == 404
    data = response.get_json()
    assert data["message"] == "router not found"
    assert data["detail"] == {}


def test_missing_cpu_returns_standard_error_shape(client, db_session):
    response = client.get("/api/cpus/not-found")

    assert response.status_code == 404
    data = response.get_json()
    assert data["message"] == "cpu not found"
    assert data["detail"] == {}
