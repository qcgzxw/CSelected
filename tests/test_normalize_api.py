def test_legacy_normalize_endpoint_is_not_exposed(client):
    response = client.post("/api/ingestion/normalize", json={"raw_record_ids": [1]})

    assert response.status_code == 404
