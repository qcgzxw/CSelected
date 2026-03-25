def test_get_brands_returns_brand_counts(client, db_session, sample_catalog_data):
    response = client.get("/api/brands")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "asus"
    assert data["items"][0]["router_count"] == 1
    assert data["items"][0]["series_count"] == 1
    assert data["items"][0]["logo_url"] == "https://example.com/asus.svg"


def test_get_brand_detail_returns_summary(client, db_session, sample_catalog_data):
    response = client.get("/api/brands/asus")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["slug"] == "asus"
    assert data["router_count"] == 1
    assert data["official_site"] == "https://www.asus.com"
