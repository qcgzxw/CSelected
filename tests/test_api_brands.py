def test_get_brands_returns_brand_cards_with_counts_and_intro(client, db_session, sample_catalog_data):
    response = client.get("/api/brands")

    assert response.status_code == 200
    data = response.get_json()
    item = data["items"][0]
    assert data["meta"]["total"] == 1
    assert item["slug"] == "asus"
    assert item["router_count"] == 1
    assert item["logo_url"] == "https://example.com/asus.svg"
    assert item["intro_short"] == "华硕路由器"
    assert item["brand_tier"] == "premium"


def test_get_brand_detail_returns_brand_header(client, db_session, sample_catalog_data):
    response = client.get("/api/brands/asus")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["slug"] == "asus"
    assert data["intro_full"] == "ASUS brand introduction for router selection"
    assert data["router_count"] == 1
    assert data["logo_url"] == "https://example.com/asus.svg"
    assert data["country_code"] == "TW"


def test_get_brand_routers_returns_paged_router_cards(client, db_session, sample_catalog_data):
    response = client.get("/api/brands/asus/routers?page=1&page_size=20")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    item = data["items"][0]
    assert item["slug"] == "asus-rt-be88u"
    assert item["price"]["new"]["price_cny"] == 1999
    assert item["tags"] == ["WiFi 7", "2.5G 网口", "10G 网口", "USB 3.0"]
