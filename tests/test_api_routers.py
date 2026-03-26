def test_get_routers_returns_router_cards_with_price_and_tags(client, db_session, sample_catalog_data):
    response = client.get("/api/routers")

    assert response.status_code == 200
    data = response.get_json()
    item = data["items"][0]
    assert data["meta"]["total"] == 1
    assert item["slug"] == "asus-rt-be88u"
    assert item["brand"]["slug"] == "asus"
    assert item["price"]["new"]["price_cny"] == 1999
    assert item["price"]["used"]["price_cny"] == 1350
    assert "WiFi 7" in item["tags"]
    assert item["summary_specs"]["port_2_5g_count"] == 0
    assert item["summary_specs"]["port_10g_count"] == 1


def test_get_router_detail_returns_page_sections(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/asus-rt-be88u")

    assert response.status_code == 200
    data = response.get_json()
    assert data["slug"] == "asus-rt-be88u"
    assert data["hero"]["new_price_cny"] == 1999
    assert data["overview"]["market_status"] == "active"
    assert data["specs"]["ram_mb"] == 1024
    assert data["cpu"]["single_core_score"] == 520
    assert data["compare_fields"]["port_10g_count"] == 1


def test_get_routers_validates_query_params_with_apiflask_errors(client, db_session, sample_catalog_data):
    response = client.get("/api/routers?page=0&page_size=101")

    assert response.status_code == 422
    data = response.get_json()
    assert data["message"] == "Validation error"
    assert "page" in data["detail"]["query"]
    assert "page_size" in data["detail"]["query"]
