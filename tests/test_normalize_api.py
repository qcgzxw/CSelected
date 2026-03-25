def test_post_normalize_endpoint_normalizes_raw_record(client, db_session):
    page_response = client.post(
        "/api/ingestion/source-pages",
        json={
            "site_key": "asus-official",
            "site_name": "ASUS Official",
            "site_type": "official",
            "page_url": "https://www.asus.com/router/rt-be88u",
            "page_type": "product",
            "external_id": "rt-be88u",
            "title": "RT-BE88U",
        },
    )
    source_page_id = page_response.get_json()["item"]["id"]

    raw_response = client.post(
        "/api/ingestion/raw-router-records",
        json={
            "source_page_id": source_page_id,
            "site_key": "asus-official",
            "source_url": "https://www.asus.com/router/rt-be88u",
            "record_type": "router_model",
            "external_record_id": "rt-be88u",
            "brand_text": "ASUS",
            "model_text": "RT-BE88U",
            "title_text": "ASUS RT-BE88U",
            "cpu_text": "Broadcom BCM4916",
            "price_text": "1999",
            "raw_data_json": {
                "wifi_generation_main": "WiFi 7",
                "ram_mb": 1024,
            },
        },
    )
    raw_record_id = raw_response.get_json()["item"]["id"]

    response = client.post("/api/ingestion/normalize", json={"raw_record_ids": [raw_record_id]})

    assert response.status_code == 200
    data = response.get_json()["items"]
    assert len(data) == 1
    assert data[0]["router_model_id"] is not None
