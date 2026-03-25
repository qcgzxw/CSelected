def test_get_filter_metadata_returns_brands_and_wifi_options(client, db_session, sample_catalog_data):
    response = client.get("/api/meta/filters")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["brands"][0]["slug"] == "asus"
    assert data["wifi_generations"][0]["value"] == "WiFi 7"
    assert [item["key"] for item in data["highlights"]] == ["wifi7", "port_2_5g", "port_10g", "usb3"]
