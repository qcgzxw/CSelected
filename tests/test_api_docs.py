def test_openapi_json_endpoint_exposes_router_paths(client, db_session):
    response = client.get("/api/openapi.json")

    assert response.status_code == 200
    data = response.get_json()
    assert data["openapi"].startswith("3.")
    assert "/api/routers" in data["paths"]
    assert "/api/routers/{slug}" in data["paths"]
    assert "/api/brands/{slug}/routers" in data["paths"]
    assert "/api/cpus/rankings" in data["paths"]
    assert "/api/rankings/routers" in data["paths"]
    assert "/api/router-filters" in data["paths"]
    assert "/api/ingestion/source-pages" not in data["paths"]
    assert "/api/ingestion/raw-router-records" not in data["paths"]
    assert "/api/ingestion/normalize" not in data["paths"]


def test_apidocs_endpoint_serves_swagger_ui_shell(client, db_session):
    response = client.get("/api/apidocs")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "SwaggerUIBundle" in body
    assert "/api/openapi.json" in body
