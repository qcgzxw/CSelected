def test_compare_routers_returns_selected_models(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "asus-rt-be88u"
    assert data["items"][0]["specs"]["ram_mb"] == 1024
    assert data["items"][0]["firmware_supports"][0]["support_status"] == "community"
