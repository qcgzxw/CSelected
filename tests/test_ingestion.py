def test_create_source_page_via_ingestion_api(client, db_session):
    response = client.post(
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

    assert response.status_code == 201
    data = response.get_json()["item"]
    assert data["site_key"] == "asus-official"
    assert data["page_type"] == "product"


def test_create_raw_router_record_via_ingestion_api(client, db_session):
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

    response = client.post(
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
        },
    )

    assert response.status_code == 201
    data = response.get_json()["item"]
    assert data["brand_text"] == "ASUS"
    assert data["model_text"] == "RT-BE88U"
