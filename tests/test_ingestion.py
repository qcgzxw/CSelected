def test_legacy_ingestion_endpoints_are_not_exposed(client):
    for path in (
        "/api/ingestion/source-pages",
        "/api/ingestion/raw-router-records",
        "/api/ingestion/normalize",
    ):
        response = client.post(path, json={})
        assert response.status_code == 404
