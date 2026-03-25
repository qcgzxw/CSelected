def test_router_filter_metadata_exposes_price_and_interface_options(client, db_session, sample_catalog_data):
    response = client.get("/api/router-filters")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["brands"][0]["slug"] == "asus"
    assert "price_ranges" in data
    assert "interfaces" in data
    assert "highlights" in data
    assert "wifi_generations" in data
