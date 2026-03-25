def test_get_routers_returns_paginated_items(client, db_session, sample_catalog_data):
    response = client.get("/api/routers")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "asus-rt-be88u"
    assert data["items"][0]["model_name"] == "RT-BE88U"
    assert data["items"][0]["market_status"] == "active"
    assert data["items"][0]["band_count"] == 3
    assert data["items"][0]["mesh_support"] is True
    assert data["items"][0]["usb_support"] is True
    assert data["items"][0]["flashable_status_cached"] == "community"
    assert data["items"][0]["is_recommended"] is True
    assert data["items"][0]["brand"]["slug"] == "asus"
    assert data["items"][0]["cpu"]["slug"] == "bcm4916"


def test_get_router_detail_returns_structured_sections(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/asus-rt-be88u")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["slug"] == "asus-rt-be88u"
    assert data["specs"]["ram_mb"] == 1024
    assert data["specs"]["port_10g_count"] == 1
    assert float(data["scores"]["overall_score"]) == 90.1
    assert data["editorial"]["short_recommendation"] == "适合高带宽与插件玩法"
    assert data["editorial"]["pros"] == ["性能强", "接口丰富"]
    assert data["firmware_supports"][0]["firmware_type"] == "openwrt"
    assert data["commerce_links"][0]["merchant"] == "jd"
    assert data["sources"][0]["role"] == "official"
